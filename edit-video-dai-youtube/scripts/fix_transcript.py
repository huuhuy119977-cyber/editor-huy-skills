"""Sửa lỗi nhận dạng (rà tay) rồi căn lại thời gian từng từ -> work/words_fixed.json (danh sách phẳng {w,s,e}).
Từ khớp giữ mốc Whisper; từ sửa/thêm được nội suy giữa các neo."""
import json, os, re, difflib, unicodedata
BASE = os.path.dirname(os.path.abspath(__file__)); WK = os.path.join(BASE, "..", "work")
tr = json.load(open(os.path.join(WK, "transcript.words.json"), encoding="utf-8"))

FIX = {
0: "Một bản nâng cấp mới dành cho bạn nào thích làm phim, thích dựng phim bằng AI. Với Film Studio phiên bản 2.0 này của Topview AI, bạn sẽ đóng vai trò như một đạo diễn trong quá trình sản xuất phim AI của các bạn, cho bạn cái khả năng kiểm soát tốt hơn, giúp cho sản phẩm của bạn làm ra sẽ đúng ý hơn, giúp tiết kiệm được rất là nhiều thời gian và công sức, và đặc biệt là tiết kiệm được rất là nhiều credit của các bạn, tránh cái việc là các bạn phải prompt đi, prompt lại nhiều lần.",
1: "Và phần cuối video này mình sẽ còn chia sẻ về chi phí và cũng như là cái gói để các bạn có thể tạo video Seedance 2.5 không giới hạn nha các bạn",
6: "Các bạn có thể thấy là Topview AI có rất là nhiều cái tính năng và cũng như là những cái bộ công cụ dành riêng cho cái việc dựng phim",
8: "Đây là cái tính năng giúp cho các bạn có thể xây dựng toàn bộ một cái thế giới 3D riêng của các bạn",
13: "Hay là những cái dạng video Depth Extraction, trích xuất các phần chiều sâu",
20: "Thì mình cũng đã từng làm một cái video chia sẻ ở trên cái kênh YouTube, fanpage của mình",
22: "Và cũng như là cái tính năng AI Agent ở đây",
25: "Các bạn cứ lên YouTube tìm từ khóa là",
26: "Editor Huy Topview AI",
28: "Rồi ở đây thì mình sẽ bắt đầu với cái tính năng",
29: "Mà mình thấy đánh giá rất là cao là 3D Builder ở đây",
35: "Hình ảnh riêng rồi và các bạn muốn",
36: "mình muốn gọi là tái tạo cái hình ảnh đó thành một cái thế giới 3D để các bạn có thể chỉnh sửa cái",
37: "thế giới 3D của bạn thì các bạn cũng chỉ cần tải lên hình ảnh nha. Ở đây mình sẽ tải lên hình ảnh nè",
38: "đây, giả sử mình có một cái cảnh phim là một cô gái đang chạy ở trong một cái bối cảnh như thế này và",
39: "trong cái bối cảnh phim này nó sẽ có những cái tòa nhà xung quanh này đấy và cũng như là những",
44: "Rồi, về cái việc là chọn model.",
45: "Thì ở đây các bạn có thể chọn những cái model hàng đầu ở đây để nó xây dựng cái thế giới 3D riêng của các bạn nha.",
46: "Ví dụ ở đây chúng ta có thể sử dụng là GPT-6 Astra hoặc là những cái model của Claude.",
47: "Ví dụ như là Claude Fable 5 hoặc là Claude Opus 5 ở đây.",
48: "Tuy nhiên những cái model này thì cái giá nó sẽ hơi cao nha các bạn.",
53: "Còn nếu những cái ở thế giới nó đơn giản",
55: "Cái model là Qwen 3.8 Flash ở đây nha",
61: "Ok, vậy là sau khoảng 5 phút 10 giây",
66: "3 cái nhân vật phụ và cũng như là xung quanh là những cái tòa nhà",
81: "Các bạn có thể đổi cái góc nhìn như thế này",
99: "Rồi thì ở đây, tiếp theo là chúng ta sẽ cần trích xuất cái phần cảnh 3D",
100: "Mà chúng ta muốn sử dụng để tạo hình ảnh hoặc là tạo video để cho nó trùng nhất ha",
105: "các bạn hãy thoát ra ngoài nè",
111: "rồi ở đây thì nó tag sẵn luôn",
120: "Ok, và mình sẽ tag cái hình nhân vật này",
125: "Bây giờ tiếp theo là mình cứ tạo tiếp",
132: "Là cái tính năng Click to Edit nè",
149: "những cái nhân vật đằng sau như thế này",
158: "Cái tính năng Click to Edit này",
169: "Rồi ở đây mình sẽ bấm vào ở đây",
171: "mình sẽ vào à, các bạn phải kéo bên phải, các bạn quên mất, mình sẽ vào đây, rồi ở đây mình sẽ",
172: "viết một cái câu cũng rất là đơn giản như hồi nãy, rằng là tham chiếu hình ảnh 3D này, ở đây mình sẽ xóa",
173: "cái này đi, mình sẽ dán nhân vật của mình vào, rồi ở đây mình sẽ thay cả nhân vật của mình vào ha, rồi thì",
174: "trước khi mà mình tạo video nha thì ở đây mình sẽ có nhiều thứ để mà nói cho bạn lắm, đầu tiên là cái",
175: "phần Style, đây các bạn dễ xem hơn rồi ha, thì các bạn có thể thấy là ở đây nó có đầy đủ những cái",
176: "những cái style, những cái phong cách làm phim cho các bạn, và ví dụ như bạn đang muốn làm một cái bộ",
177: "phim hành động, điện ảnh, nó xịn xò như thế này thì mình có thể chọn cái thể loại này ha, hoặc",
178: "là các bạn có thể chọn nhiều cái loại khác, ví dụ như là những thể loại màu hường như thế này, là ở",
179: "đây nó sẽ có những cái phần camera này, những cái chuyển động camera nó được preset, được làm sẵn",
180: "đó các bạn ha, rất là đầy đủ, thì mình thấy cái điểm này rất là hay dành cho bạn nào gọi là không chuyên",
181: "nghiệp, như mình gọi là nghiệp dư như mình, nhưng mà vẫn muốn kiểm soát tối đa cái cảnh",
182: "phim của mình thì ở đây nó cũng sẽ có đầy đủ cho các bạn nha đấy, hoặc là cái phần Color, màu sắc",
183: "này, đầy đủ những cái thể loại cho chúng ta, từ những cái thể loại màu hường như thế này hoặc là",
184: "những cái loại làm phim nó hơi kịch tính hoặc là kinh dị như thế này đó, ở đây nó cũng sẽ có luôn",
185: "cái phần ánh sáng, tức là nó đã làm sẵn hết rồi, tiếp theo tới cái phần mà mình rất là thích nữa là",
186: "các bạn vào cái phần này nè, ở đây nó sẽ có cái phần là bản nháp này các bạn ha, đây là cái phần mà mình",
187: "mình rất là thích, bởi vì các bạn biết đấy, để mà tạo ra một cái video, đặc biệt là với cái bộ",
188: "Seedance 2.5 này là giá nó khá là cao các bạn, thì cái phần cuối video mình sẽ nói cách để các bạn có",
189: "cái gói tạo video không giới hạn với Seedance 2.5 nha các bạn ha. Còn bây giờ mình sẽ nói cái phần là",
190: "chi phí này, nó có cái tính năng là bản nháp 480, tức là các bạn sẽ tạo ra một cái video với cái",
191: "độ phân giải thấp trước với cái chi phí là cực kỳ thấp các bạn. Ví dụ đây 720 nha. Ví dụ như là",
193: "Thì với Seedance 2.5",
198: "Thì ở đây mình sẽ bật cái mode là",
204: "Tí nữa mình sẽ hướng dẫn các bạn upscale",
211: "Và sẽ còn tốt hơn nữa",
227: "Nhưng với cái phần credit nha các bạn",
237: "Rẻ chỉ còn có 1 phần 3 hoặc là 1 nửa thôi",
239: "Cái bản nháp của Seedance 2.5",
244: "là Clip Edit nè. Đây là các tính năng giúp các bạn chỉnh sửa cả video của bạn giống như là các bạn",
245: "chỉnh sửa hình ảnh luôn, thì ở đây mình sẽ bấm vào cái phần này, thì ở đây các bạn chỉ cần bôi ha. Đây",
246: "các bạn có thể bôi những cái vị trí, những cái nhân vật hoặc là bất kỳ cái thành phần nào, và các bạn",
247: "bấm vào Ask AI chat, sau đó các bạn chỉ cần nói ra là tôi muốn chỉnh sửa những cái nhân vật này, ví dụ",
248: "như cái nhân vật này thành nhân vật nữ, hoặc là cho những cái zombie này thành những chú hề chẳng hạn",
255: "Các bạn xem lại ở trên kênh YouTube Editor Huy của mình nha",
257: "Là cái Depth Extraction",
259: "Các bạn có thể trích xuất cái độ sâu",
260: "Của cái video gốc của các bạn",
267: "Các bạn có thể bắt chước",
270: "Hoặc là bất cứ ai vào",
271: "Trong một cái bối cảnh khác luôn",
272: "Và ngoài ra ở trên Film Studio của Topview AI",
273: "Nó còn có một cái Core Skill",
280: "Nói chung thì mình thấy Topview AI",
282: "Mà dành riêng cho việc làm phim, làm video, quảng cáo cho chúng ta",
284: "Và ngoài ra thì",
287: "Rất là xịn của Topview AI",
289: "Claude Code hoặc là ChatGPT Codex",
290: "Tức là các bạn vào ChatGPT",
293: "UGC hoặc là workflow làm phim các thứ",
295: "mình làm về Topview AI rất là nhiều",
296: "thì các bạn cứ lên kênh YouTube của mình",
297: "các bạn gõ là Editor Huy Topview AI",
298: "nó sẽ ra nhiều những cái video",
299: "mà mình hướng dẫn về Topview AI nha",
303: "rồi các bạn hãy vào cái phần bảng giá ở đây",
305: "là Topview AI họ có một cái chương trình",
308: "không giới hạn với những model này, và cũng như cái model tạo",
309: "video số một ngày nay là Seedance 2.5, tạo video không giới hạn là không tốn credit nha các bạn ha",
310: "Thì với những model trên thì các bạn sẽ không giới hạn trong vòng một năm, đây 365 ngày, còn với",
311: "Seedance 2.5 thì không giới hạn trong vòng 30 ngày như thế này nha các bạn, thì các bạn lưu ý là cái",
312: "những video mà các bạn chọn tạo không giới hạn, tức là tạo không tốn credit, thì nó",
313: "sẽ hơi lâu nha các bạn, hơi lâu bởi vì những ai mà đã mua cái gói, cái chương trình này của",
314: "Topview thì họ cũng bật cái phần không giới hạn này lên nên là sẽ chạy lâu, đó là chuyện hiển",
315: "nhiên, chuyện bình thường như vậy ha. Thì mình sẽ thấy nó sẽ thích hợp trong cái việc là bạn muốn test",
316: "thử, hoặc là các bạn chạy những cái này, các bạn để tối, sáng mai các bạn kiểm tra cái thành",
317: "quả của bạn, thì mình thấy cái này nó sẽ phù hợp cho những bạn đó nha. Rồi để mà các bạn nhận",
318: "được cái gói này thì các bạn cần mua cho mình cái gói Ultra đây nha các bạn ha, đây cái gói Ultra theo",
319: "năm như thế này, annual ở đây, và nó đang giảm lên đến 67 phần trăm như thế này nha các bạn, từ 150",
320: "đô mà giảm còn xuống 50 đô như thế này, giảm tới 2 phần 3, thì cái chương trình này nó không kéo",
321: "dài đâu nha các bạn, nó cũng sẽ có giới hạn nên là các bạn hãy xem xét kỹ nha. Thì cái thông tin, cái",
322: "đường link để các bạn có thể truy cập mua Topview cái gói này với cái giá tốt nhất và cũng",
323: "như là đăng ký mới dành cho bạn nào chưa có tài khoản nhận một ít cái credit miễn phí mình sẽ",
324: "để dưới phần mô tả của cái video nha. Và nếu các bạn thấy video này hữu ích đừng quên là",
}
GLOBAL = [(r"Top ?View(er)?", "Topview"), (r"\bYoutube\b", "YouTube"), (r"\bmô đô\b", "model")]


def norm(w): return re.sub(r"[^\w]", "", unicodedata.normalize("NFC", w.lower()))


def align(orig, new_tokens, s0, e0):
    """orig=[{w,s,e}] new_tokens=[str] -> [{w,s,e}] mốc nội suy."""
    a = [norm(x["w"]) for x in orig]; b = [norm(x) for x in new_tokens]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    anchors = {}  # idx in new -> (s,e)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1): anchors[j1 + k] = (orig[i1 + k]["s"], orig[i1 + k]["e"])
    out = [None] * len(new_tokens)
    for j, v in anchors.items(): out[j] = v
    j = 0
    while j < len(out):
        if out[j] is None:
            k = j
            while k < len(out) and out[k] is None: k += 1
            left = out[j - 1][1] if j > 0 else s0
            right = out[k][0] if k < len(out) else e0
            right = max(right, left + 0.08 * (k - j))
            span = right - left; lens = [max(1, len(re.sub(r"\W", "", new_tokens[q]))) for q in range(j, k)]; tot = sum(lens); acc = left
            for q, ln in zip(range(j, k), lens):
                d = span * ln / tot; out[q] = (acc, acc + d); acc += d
            j = k
        else: j += 1
    return [{"w": new_tokens[q], "s": round(out[q][0], 2), "e": round(out[q][1], 2)} for q in range(len(new_tokens))]


flat = []
for i, sg in enumerate(tr):
    orig = [{"w": w["w"].strip(), "s": w["s"], "e": w["e"]} for w in sg["words"] if w["w"].strip()]
    if not orig: continue
    toks = FIX[i].split() if i in FIX else [w["w"] for w in orig]
    ws = align(orig, toks, orig[0]["s"], orig[-1]["e"]) if i in FIX else orig
    for w in ws:
        for pat, rep in GLOBAL: w["w"] = re.sub(pat, rep, w["w"])
    flat += ws
# bỏ chữ đệm Whisper còn sót
flat = [w for w in flat if norm(w["w"]) not in ("ờ", "ừ", "ừm", "ờm", "hừm")]
json.dump(flat, open(os.path.join(WK, "words_fixed.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(len(flat), "từ;", len(FIX), "đoạn đã sửa")
