// Dữ liệu game: tướng, lính, địch, bản đồ, trang bị. Muốn cân bằng lại thì sửa ở đây.
const FAC={thuc:{n:'Thục',g:'蜀',c:'#3fae4b'},nguy:{n:'Ngụy',g:'魏',c:'#4a86e0'},ngo:{n:'Ngô',g:'吳',c:'#e0503c'},quan:{n:'Quần hùng',g:'群',c:'#b06fd8'}};
const QUAL=[{n:'Lương tướng',c:'#6fb7ff',m:1,cost:70},{n:'Danh tướng',c:'#d58bff',m:1.3,cost:100},{n:'Thần tướng',c:'#ffd24a',m:1.7,cost:140}];
// atk: lực đánh, spd: đòn/giây, rg: tầm (ô), hit: kiểu đánh
const WP={
 dao:{n:'Đao',atk:27,spd:.9,rg:1.7,hp:460,arm:30,hit:'cleave'},
 thuong:{n:'Thương',atk:24,spd:1,rg:2.2,hp:400,arm:20,hit:'pierce'},
 kiem:{n:'Kiếm',atk:30,spd:1.2,rg:1.65,hp:420,arm:25,hit:'one'},
 kich:{n:'Kích',atk:37,spd:.75,rg:1.9,hp:520,arm:30,hit:'cleave'},
 cung:{n:'Cung',atk:21,spd:1.1,rg:3.5,hp:260,arm:5,hit:'arrow'},
 quat:{n:'Quạt',atk:23,spd:.75,rg:2.9,hp:260,arm:5,hit:'orb'}};
const SK={
 line:{d:'Phóng khí rồng xuyên thẳng hàng địch',m:3.2},nova:{d:'Quét sạch địch xung quanh',m:2.8},
 rain:{d:'Mưa tên trút xuống 10 mục tiêu',m:1.6},fire:{d:'Đốt cháy một vùng trong 4 giây',m:1.1},
 ice:{d:'Đóng băng, làm chậm địch 3 giây',m:1.8},stun:{d:'Choáng địch trong vùng 1,6 giây',m:1.8},
 bolt:{d:'Sét lan qua 7 mục tiêu',m:2},heal:{d:'Hồi máu toàn quân, tăng nộ',m:.35},
 buff:{d:'Quân xung quanh tăng 35% sức đánh trong 6 giây',m:1},exec:{d:'Một đòn chí mạng cực mạnh',m:9}};
// hair: short long pony bun spiky | hat: none helm plume scholar band crown turban bald tiger flower
const HEROES=[
 ['luubi','Lưu Bị','thuc',1,'kiem','Nhân đức','buff',{hair:'bun',hc:'#2a1c18',hat:'crown',ac:'#e6b93d',robe:'#2f8f4e',trim:'#ffe08a',cape:'#1f5f36',beard:'short'}],
 ['quanvu','Quan Vũ','thuc',2,'dao','Thanh Long trảm','line',{skin:'#d9694a',hair:'long',hc:'#1c1512',hat:'band',ac:'#2f9a56',robe:'#1f7a45',trim:'#f3c94f',cape:'#14522d',beard:'long'}],
 ['truongphi','Trương Phi','thuc',1,'thuong','Tiếng thét Trường Bản','stun',{skin:'#b87850',hair:'spiky',hc:'#18110f',hat:'band',ac:'#b3271c',robe:'#33302f',trim:'#c9c2b5',beard:'bushy'}],
 ['trieuvan','Triệu Vân','thuc',2,'thuong','Long đảm','line',{hair:'pony',hc:'#e9e4da',hat:'helm',ac:'#e8c04c',robe:'#f0f3f7',trim:'#4aa3df',cape:'#5c86a8'}],
 ['masieu','Mã Siêu','thuc',2,'thuong','Tây Lương thiết kỵ','nova',{hair:'pony',hc:'#7a4a25',hat:'plume',ac:'#dfe5ea',robe:'#c9d3dc',trim:'#c43a2c',cape:'#8d2018'}],
 ['hoangtrung','Hoàng Trung','thuc',1,'cung','Bách bộ xuyên dương','exec',{hair:'bun',hc:'#d8d5cd',hat:'helm',ac:'#c98a2d',robe:'#a9672a',trim:'#f3d487',beard:'long',bc:'#e5e2da'}],
 ['giacat','Gia Cát Lượng','thuc',2,'quat','Bát trận đồ','ice',{hair:'long',hc:'#221a1a',hat:'scholar',ac:'#e9eef0',robe:'#f2f0e6',trim:'#4d9fae',cape:'#a9ced3',beard:'goatee'}],
 ['bangthong','Bàng Thống','thuc',1,'quat','Liên hoàn kế','fire',{skin:'#d6a271',hair:'spiky',hc:'#3b2a20',hat:'scholar',ac:'#6b4a8f',robe:'#7d5aa5',trim:'#e6c25a',beard:'short'}],
 ['nguydien','Ngụy Diên','thuc',0,'dao','Phản cốt','nova',{skin:'#c98960',hair:'short',hc:'#2c1712',hat:'helm',ac:'#7a2f28',robe:'#8e3a2d',trim:'#d9b45b',beard:'goatee'}],
 ['taothao','Tào Tháo','nguy',2,'kiem','Ngụy Vũ huy tiên','buff',{hair:'bun',hc:'#1d1718',hat:'crown',ac:'#d9b13b',robe:'#26376e',trim:'#e8c55a',cape:'#7d1f2a',beard:'goatee'}],
 ['dienvi','Điển Vi','nguy',1,'kich','Cổ chi ác lai','nova',{skin:'#b9794c',hair:'none',hat:'bald',robe:'#5b4a3f',trim:'#c0a36a',beard:'bushy'}],
 ['huachu','Hứa Chử','nguy',1,'dao','Hổ si','exec',{skin:'#d99a6b',hair:'short',hc:'#2a1a14',hat:'tiger',ac:'#e39a35',robe:'#3e5f94',trim:'#e6c25a',beard:'short'}],
 ['hahaudon','Hạ Hầu Đôn','nguy',1,'dao','Nuốt mắt','nova',{hair:'spiky',hc:'#201a1f',hat:'band',ac:'#3866c0',robe:'#2e4f95',trim:'#b8c7e6',patch:1,beard:'goatee'}],
 ['hahauuyen','Hạ Hầu Uyên','nguy',0,'cung','Thần tốc','rain',{hair:'short',hc:'#4a2f1f',hat:'helm',ac:'#4c78c2',robe:'#3d62a0',trim:'#dce6f5'}],
 ['truonglieu','Trương Liêu','nguy',2,'kich','Uy chấn Tiêu Dao Tân','stun',{hair:'long',hc:'#2b2024',hat:'plume',ac:'#4568b8',robe:'#4b3a86',trim:'#e6c25a',cape:'#24305f',beard:'short'}],
 ['tumay','Tư Mã Ý','nguy',2,'quat','Lang cố','bolt',{hair:'long',hc:'#5d5a66',hat:'scholar',ac:'#3a2d57',robe:'#4a3a70',trim:'#b79be8',cape:'#251c3b',beard:'goatee'}],
 ['quachgia','Quách Gia','nguy',1,'quat','Thiên đố','ice',{hair:'long',hc:'#6f8fb8',hat:'none',robe:'#7fb2dc',trim:'#f1f6fb',cape:'#4b79a6'}],
 ['nhanluong','Nhan Lương','quan',0,'dao','Hà Bắc dũng','nova',{skin:'#cf8f63',hair:'short',hc:'#3a1f16',hat:'helm',ac:'#9a7a35',robe:'#a88a3d',trim:'#5b3b17',beard:'bushy'}],
 ['tonquyen','Tôn Quyền','ngo',1,'kiem','Chế hành','heal',{hair:'bun',hc:'#5a2f22',hat:'crown',ac:'#e6b93d',robe:'#b8322a',trim:'#ffd97a',cape:'#6f1712',beard:'short',bc:'#7a4a8a'}],
 ['tonsach','Tôn Sách','ngo',2,'thuong','Tiểu Bá Vương','nova',{hair:'spiky',hc:'#6a3a20',hat:'band',ac:'#f0c040',robe:'#d2402e',trim:'#ffd97a',cape:'#8a1d14'}],
 ['chudu','Chu Du','ngo',2,'quat','Hỏa thiêu Xích Bích','fire',{hair:'long',hc:'#3a1f1c',hat:'band',ac:'#d9382a',robe:'#e0523f',trim:'#fff0c8',cape:'#a02a20'}],
 ['camninh','Cam Ninh','ngo',1,'dao','Bách kỵ kiếp doanh','exec',{skin:'#cf8f63',hair:'spiky',hc:'#e0b445',hat:'band',ac:'#2f8f93',robe:'#2b7075',trim:'#f1c452'}],
 ['thaisutu','Thái Sử Từ','ngo',1,'cung','Tín nghĩa','rain',{hair:'pony',hc:'#2a201c',hat:'helm',ac:'#c9502e',robe:'#b5462f',trim:'#efe3c4'}],
 ['thuonghuong','Tôn Thượng Hương','ngo',1,'cung','Cung yêu cơ','rain',{fem:1,hair:'pony',hc:'#8a3b22',hat:'flower',ac:'#ff8fa8',robe:'#e85a6b',trim:'#ffe3a0'}],
 ['lucton','Lục Tốn','ngo',2,'quat','Hỏa thiêu liên doanh','fire',{hair:'short',hc:'#a5652c',hat:'scholar',ac:'#e8d9b0',robe:'#e9a23b',trim:'#a62a1f',cape:'#a62a1f'}],
 ['hoangcai','Hoàng Cái','ngo',0,'kich','Khổ nhục kế','fire',{skin:'#c98960',hair:'bun',hc:'#c9c4ba',hat:'band',ac:'#a62a1f',robe:'#7d3b2b',trim:'#d6b06a',beard:'bushy',bc:'#d8d4ca'}],
 ['lubo','Lữ Bố','quan',2,'kich','Vô song','nova',{hair:'pony',hc:'#1f1720',hat:'plume',ac:'#f0c23e',robe:'#8c1d2f',trim:'#ffcf4d',cape:'#c42a2a'}],
 ['dieuthuyen','Điêu Thuyền','quan',1,'quat','Bế nguyệt','stun',{fem:1,hair:'long',hc:'#3a1e35',hat:'flower',ac:'#ffd1e0',robe:'#f08fb6',trim:'#fff0f5',cape:'#c95a90'}],
 ['hoada','Hoa Đà','quan',1,'quat','Thanh nang','heal',{hair:'bun',hc:'#efece4',hat:'none',robe:'#6fa86a',trim:'#f0ead0',beard:'long',bc:'#f2efe8'}],
 ['truonggiac','Trương Giác','quan',1,'quat','Lôi công trợ ta','bolt',{hair:'long',hc:'#4a3a2a',hat:'turban',ac:'#f0c02e',robe:'#d9a527',trim:'#7a4a12',beard:'long'}],
 ['viensthieu','Viên Thiệu','quan',0,'kiem','Tứ thế tam công','buff',{hair:'bun',hc:'#2c1d15',hat:'crown',ac:'#d9b13b',robe:'#c49a34',trim:'#6a3f16',beard:'goatee'}],
 ['chucdung','Chúc Dung','quan',0,'thuong','Hỏa thần','fire',{fem:1,skin:'#c98f64',hair:'spiky',hc:'#c23a1e',hat:'band',ac:'#ffcc3a',robe:'#7a3a1c',trim:'#ffb53a'}]
].map(([id,n,fac,q,wp,sn,sk,look])=>({id,n,fac,q,wp,sn,sk,look}));
const H=Object.fromEntries(HEROES.map(h=>[h.id,h]));
// Kĩ năng liên hợp: đủ mặt trên trận thì cả nhóm mạnh lên
const COMBO=[
 {n:'Kết nghĩa vườn đào',m:['luubi','quanvu','truongphi'],b:.3},{n:'Ngũ hổ tướng',m:['quanvu','truongphi','trieuvan','masieu','hoangtrung'],b:.5},
 {n:'Ngọa Long Phượng Sồ',m:['giacat','bangthong'],b:.3},{n:'Hổ vệ quân',m:['taothao','dienvi','huachu'],b:.35},
 {n:'Hạ Hầu huynh đệ',m:['hahaudon','hahauuyen'],b:.25},{n:'Mưu sĩ Ngụy quốc',m:['tumay','quachgia'],b:.3},
 {n:'Song bích Giang Đông',m:['tonsach','chudu'],b:.35},{n:'Lửa Đông Ngô',m:['chudu','lucton','hoangcai'],b:.4},
 {n:'Huynh muội họ Tôn',m:['tonquyen','thuonghuong'],b:.25},{n:'Anh hùng mỹ nhân',m:['lubo','dieuthuyen'],b:.35},
 {n:'Kẻ địch xứng tầm',m:['truonglieu','camninh'],b:.25},{n:'Hà Bắc tứ trụ',m:['viensthieu','nhanluong'],b:.25}];
const SOLD=[
 {id:'s_dao',n:'Đao binh',wp:'dao',cost:40,m:.62,look:{hair:'short',hc:'#2a1c18',hat:'helm',ac:'#8a6a3a',robe:'#a5452f',trim:'#d9b36a'}},
 {id:'s_thuong',n:'Thương binh',wp:'thuong',cost:45,m:.62,look:{hair:'short',hc:'#2a1c18',hat:'helm',ac:'#5b6b7a',robe:'#3f6f8c',trim:'#cfd8de'}},
 {id:'s_cung',n:'Cung binh',wp:'cung',cost:50,m:.62,look:{hair:'short',hc:'#4a2f1f',hat:'band',ac:'#3f7a3a',robe:'#5b8a45',trim:'#e6d9a0'}},
 {id:'s_quat',n:'Thuật sĩ',wp:'quat',cost:60,m:.62,look:{hair:'long',hc:'#37304a',hat:'scholar',ac:'#4d4270',robe:'#6a5a9a',trim:'#cbbcf0'}}];
const SD=Object.fromEntries(SOLD.map(s=>[s.id,s]));
const ET={
 bo:{n:'Bộ binh',hp:1,v:.8,arm:0,r:5,s:.86,wp:'dao'},
 khien:{n:'Lính khiên',hp:1.9,v:.56,arm:70,r:8,s:.92,wp:'khien'},
 ky:{n:'Kỵ binh',hp:1.15,v:1.35,arm:10,r:7,s:.92,wp:'thuong',horse:1},
 cung:{n:'Cung thủ',hp:.85,v:.7,arm:0,r:7,s:.86,wp:'cung',atk:1,rg:2.7},
 phu:{n:'Đạo sĩ',hp:1.1,v:.62,arm:0,r:10,s:.88,wp:'quat',heal:1},
 tuong:{n:'Địch tướng',hp:15,v:.42,arm:45,r:60,s:1.45,atk:2.4,rg:1.9,boss:1}};
// Đường đi theo ô (bản ngang 15x11; điện thoại dọc tự lật trục)
const GW=15,GH=11;
const MAPS=[
 {n:'Loạn Khăn Vàng',th:'grass',p:[[-1,2],[4,2],[4,8],[8,8],[8,2],[12,2],[12,8]],w:[[14,-1],[14,3],[14.4,6],[14,12]],
  army:'#d8a826',boss:['truonggiac','nhanluong','viensthieu']},
 {n:'Ải Hổ Lao',th:'brick',p:[[-1,5],[2,5],[2,1],[6,1],[6,9],[10,9],[10,2],[13,2],[13,8]],w:null,
  army:'#7a3b86',boss:['nhanluong','truonglieu','lubo']},
 {n:'Trận Quan Độ',th:'autumn',p:[[-1,9],[4,9],[4,5],[1,5],[1,1],[7,1],[7,8],[12,8],[12,3]],w:[[9.6,-1],[9.2,2],[10,5],[9.4,8],[9.8,12]],
  army:'#b98a2e',boss:['viensthieu','hahaudon','taothao']},
 {n:'Xích Bích',th:'night',p:[[-1,1],[12,1],[12,4],[2,4],[2,8],[12,8]],w:[[-1,10.6],[4,10.3],[9,10.7],[16,10.3]],
  army:'#31529c',boss:['hahauuyen','huachu','truonglieu']},
 {n:'Gò Ngũ Trượng',th:'snow',p:[[-1,5],[3,5],[3,1],[8,1],[8,5],[5,5],[5,9],[11,9],[11,3],[13,3],[13,7]],w:null,
  army:'#46407a',boss:['quachgia','hahaudon','tumay']}];
const PER=6;
const BEAST=[
 {id:'long',n:'Thanh Long',c:'#2fae7a',map:3,sk:'line',d:'Rồng xanh phương Đông, bay nhanh, thở khí xuyên trận'},
 {id:'ho',n:'Bạch Hổ',c:'#dfe6ee',map:4,sk:'nova',d:'Cọp trắng phương Tây, vồ rất đau'},
 {id:'tuoc',n:'Chu Tước',c:'#ff6a2a',map:1,sk:'fire',d:'Chim lửa phương Nam, đốt cháy đội hình'},
 {id:'vu',n:'Huyền Vũ',c:'#4a6a86',map:0,sk:'stun',d:'Rùa thần phương Bắc, giáp dày, đi chậm'}];
const LORDS=[
 {n:'Đào Khiêm',city:'Từ Châu',lv:4,star:0,map:0,h:['viensthieu','nguydien'],s:4,tax:60},
 {n:'Công Tôn Toản',city:'Bắc Bình',lv:10,star:0,map:4,h:['chucdung','hahauuyen','nhanluong'],s:5,tax:110},
 {n:'Mã Đằng',city:'Tây Lương',lv:18,star:0,map:2,h:['masieu','nguydien','hoangtrung'],s:6,tax:180},
 {n:'Lưu Biểu',city:'Kinh Châu',lv:27,star:1,map:3,h:['hoangcai','camninh','thaisutu','hoada'],s:7,tax:280},
 {n:'Viên Thiệu',city:'Nghiệp Thành',lv:36,star:1,map:1,h:['viensthieu','nhanluong','truonglieu','quachgia','lubo'],s:8,tax:420},
 {n:'Tôn Quyền',city:'Kiến Nghiệp',lv:48,star:2,map:3,h:['tonquyen','tonsach','chudu','lucton','thuonghuong','camninh'],s:8,tax:620},
 {n:'Tào Tháo',city:'Hứa Xương',lv:62,star:3,map:2,h:['taothao','dienvi','huachu','truonglieu','tumay','hahaudon','quachgia'],s:9,tax:950}];
const TIER=[{n:'Thường',c:'#c9c2b5',b:.1},{n:'Tốt',c:'#7fd06a',b:.2},{n:'Hiếm',c:'#6fb7ff',b:.35},{n:'Độc đáo',c:'#e07bff',b:.5}];
const GEAR={dao:['Đao sắt','Phác Đao','Cổ Đĩnh Đao','Yển Nguyệt Đao'],thuong:['Thương gỗ','Thương thép','Nhai Giác Thương','Long Đảm Thương'],
 kiem:['Kiếm sắt','Kiếm thép','Thanh Công Kiếm','Ỷ Thiên Kiếm'],kich:['Kích sắt','Song Kích','Đại Thiết Kích','Phương Thiên Kích'],
 cung:['Cung tre','Cung sừng','Thước Họa Cung','Vạn Thạch Cung'],quat:['Quạt giấy','Quạt lông hạc','Quạt Bạch Vũ','Quạt Chu Tước']};
const ARMOR=['Giáp da','Thiết Giáp','Minh Quang Giáp','Long Lân Giáp'];
const TRINK={hp:{n:'Ngọc Bội',d:'máu',k:1.6},atk:{n:'Hổ Phù',d:'công',k:.6},spd:{n:'Nhẫn Gió',d:'tốc độ',k:.45},rg:{n:'Mắt Ưng',d:'tầm đánh',k:.3}};
