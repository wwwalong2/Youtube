"""Vẽ ảnh bằng FLUX.2-klein-4B (OpenVINO int8, CPU). Chạy 2 bước riêng để vừa 15 GB RAM:
  python imggen.py enc [tên...]     mã hóa lời mô tả trong prompts.json -> build/emb/
  python imggen.py gen [tên...]     vẽ -> build/img/*.png   (--seed N, --size WxH)
Biến môi trường KLEIN = thư mục model OpenVINO/FLUX.2-klein-4B-int8-ov"""
import json, os, pathlib, sys, time, numpy as np, openvino as ov, cv2
ROOT = pathlib.Path(__file__).parent; B = ROOT/"build"; M = pathlib.Path(os.environ["KLEIN"])
for d in ("emb", "img", "ref"): (B/d).mkdir(parents=True, exist_ok=True)
J = json.loads((ROOT/"prompts.json").read_text()); A = sys.argv[1:]; mode = A.pop(0); seed = None; size = None
if "--seed" in A: i = A.index("--seed"); seed = int(A[i+1]); del A[i:i+2]
if "--size" in A: i = A.index("--size"); size = tuple(map(int, A[i+1].split("x"))); del A[i:i+2]
names = A or [k for k in J["images"] if not J["images"][k].get("edit") and not (B/("img" if not J["images"][k].get("ref") else "ref")/f"{k}.png").exists()]
core = ov.Core(); cfg = {"PERFORMANCE_HINT": "LATENCY", "INFERENCE_NUM_THREADS": 4}
if mode == "enc":
    from tokenizers import Tokenizer
    tk = Tokenizer.from_file(str(M/"tokenizer/tokenizer.json"));
    for fn in ("disable_padding", "no_padding", "disable_truncation", "no_truncation"): getattr(tk, fn, lambda: None)()
    m = core.read_model(M/"text_encoder/openvino_model.xml"); outs = [m.output(f"hidden_states.{k}") for k in (9, 18, 27)]
    m = ov.Model(outs, m.get_parameters(), "te"); te = core.compile_model(m, "CPU", cfg)
    for k in names:
        p = J["images"][k]; full = J["style"]+" "+p["p"]
        ids = tk.encode(f"<|im_start|>user\n{full}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n", add_special_tokens=False).ids[:512]; n = len(ids)
        r = te({"input_ids": np.array([ids+[151643]*(512-n)], np.int64), "attention_mask": np.array([[1]*n+[0]*(512-n)], np.int64)})
        np.save(B/"emb"/f"{k}.npy", np.concatenate([r[i] for i in range(3)], -1).astype(np.float16)); print("enc", k, n, flush=True)
else:                                                       # gen: khử nhiễu -> build/lat; mỗi ảnh được giải mã ở tiến trình con (dec) để nhả bộ nhớ
    import subprocess; (B/"lat").mkdir(exist_ok=True)
    vc = json.loads((M/"vae_decoder/config.json").read_text()); mean = np.array(vc["bn_running_mean_data"], np.float32)[None, :, None, None]; std = np.sqrt(np.array(vc["bn_running_var_data"], np.float32)+vc["batch_norm_eps"])[None, :, None, None]
    ids = lambda t, h, w: np.stack([np.full((h, w), t), *np.mgrid[0:h, 0:w], np.zeros((h, w))], -1).reshape(1, -1, 4).astype(np.float32)
    def encode_ref(path, px):                               # px=None: giữ nguyên khổ ảnh (chế độ chỉnh ảnh "edit:<tên>")
        f = B/"ref"/f"{pathlib.Path(path).stem}_{px}.npy"
        if px is None or not f.exists():
            src = cv2.imread(str(path)); im = cv2.cvtColor(src if px is None else cv2.resize(src, (px, px), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32)/127.5-1
            ve = core.compile_model(M/"vae_encoder/openvino_model.xml", "CPU", cfg); z = ve(im.transpose(2, 0, 1)[None])[0][:, :32]; b, c, h, w = z.shape
            z = z.reshape(b, c, h//2, 2, w//2, 2).transpose(0, 1, 3, 5, 2, 4).reshape(b, c*4, h//2, w//2); np.save(f, (z-mean)/std)
        return np.load(f)
    if mode == "dec":
        vd = core.compile_model(M/"vae_decoder/openvino_model.xml", "CPU", cfg)
        for k in names:
            im = np.clip((vd(np.load(B/"lat"/f"{k}.npy"))[0][0].transpose(1, 2, 0)+1)*127.5, 0, 255).astype(np.uint8); cv2.imwrite(str(B/("ref" if J["images"][k].get("ref") else "img")/f"{k.removesuffix('_fix')}.png"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR))
        sys.exit()
    refs = {(r, px): encode_ref(B/"orig"/f"{r[5:]}.png", None) if r.startswith("edit:") else encode_ref(B/"ref"/f"{r}.png", px) for k in names for r in J["images"][k].get("refs", []) for px in [J["ref_px"]]}
    t0 = time.time(); tr = core.compile_model(M/"transformer/openvino_model.xml", "CPU", cfg).create_infer_request(); print("load", round(time.time()-t0, 1), flush=True)
    for k in names:
        p = J["images"][k]; t0 = time.time(); w, h = size or p.get("size") or J["size"]; w, h = w//16, h//16; rng = np.random.default_rng(seed if seed is not None else p.get("seed", 1)); emb = np.load(B/"emb"/f"{k}.npy").astype(np.float32)
        x = rng.normal(0, 1, (1, h*w, 128)).astype(np.float32); xid = ids(0, h, w); cond = [refs[(r, J["ref_px"])] for r in p.get("refs", [])]
        cx = [c.reshape(1, 128, -1).transpose(0, 2, 1) for c in cond]; cid = [ids(10+10*i, *c.shape[2:]) for i, c in enumerate(cond)]; tid = np.zeros((1, 512, 4), np.float32); tid[0, :, 3] = np.arange(512)
        N = 4; L = h*w; m200 = .00016927*L+.45666666; m10 = 8.73809524e-05*L+1.89833333; a = (m200-m10)/190; mu = a*N+m200-200*a
        s = np.linspace(1, 1/N, N); s = np.exp(mu)/(np.exp(mu)+(1/s-1)); s = np.append(s, 0)
        for i in range(N):
            r = tr.infer({"hidden_states": np.concatenate([x]+cx, 1), "encoder_hidden_states": emb, "timestep": np.array([s[i]], np.float32), "img_ids": np.concatenate([xid]+cid, 1), "txt_ids": tid}); x = x+(s[i+1]-s[i]).astype(np.float32)*list(r.values())[0][:, :L]
        z = x.transpose(0, 2, 1).reshape(1, 128, h, w)*std+mean; z = z.reshape(1, 32, 2, 2, h, w).transpose(0, 1, 4, 2, 5, 3).reshape(1, 32, h*2, w*2)
        np.save(B/"lat"/f"{k}.npy", z.astype(np.float32)); subprocess.run([sys.executable, __file__, "dec", k], check=True); print("gen", k, f"{w*16}x{h*16}", round(time.time()-t0, 1), flush=True)
