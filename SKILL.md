---
name: wechat-auto-publish
slug: yuangui-wechat
version: 1.2.3
displayName: 圆圭 · 公众号自动更新
summary: 公众号图文+贴图日报自动化｜选题、起标题、套圆圭绿版式、生成封面、推草稿箱全链路
description: 公众号内容自动化生产与推送。一次跑完选题取材、起标题、写正文、套圆圭绿版式、生成封面、推送草稿箱全链路；另含《AI日报》竖版贴图生产链路。全部内容只进草稿箱，发布按钮永远由人工在后台点击。当用户要求发公众号、更新公众号、公众号产文、推送草稿箱、每日两篇公众号文章、AI日报贴图、把这段话做成贴图时使用。
tags: [公众号, 内容生产, 自动化, 排版, 贴图]
license: MIT
---

# 圆圭 · 公众号自动更新

两个产出：**每天两篇图文**（A 篇「今日商业观察」＝商业新闻解读 → 服务号；B 篇书库故事 → 订阅号）和**一条 6 张竖版《AI日报》贴图**。全部只进草稿箱。

> 🔴 本版（1.2.0，2026-12-15）在原 1.1.0 基础上按「多讲故事」定调升级。核心变化：故事驱动写法、故事库接入与轮转节奏、时政风险书仅人工。改动依据见 `.workbuddy/memory/2026-12-15.md`。

## 〇、主线定位（人群 · 承诺 · 栏目）—— 2026-12-15 用户定调，最高方向

**主线人群**：想靠自己把事做成、还想一直往前走的人——创业者、想赚钱的人、想学习成长的人，都算。

**我们给什么**：每天两样东西——① 能马上用的挣钱 / 做事知识；② 当天值得知道的新工具、新资讯。帮他们成长。

**对外的关注理由（大白话，别喊「帮你成长」这种空话）**：
- 想学点真能用的挣钱本事，来这儿，我讲我自己趟过的。
- 想第一时间知道哪个新工具能帮你省事，来这儿，我每天挑好告诉你。
- 你不用懂行，我看完帮你翻译成能动手的话。

**三块产出 = 三个栏目，各有分工，别互相稀释**：

| 栏目 | 承载产出 | 给谁看、帮什么 | 写法硬要求 |
|---|---|---|---|
| 知识栏目 | B 篇（订阅号「朱宝为学日益」·书库整理） | 想学成事方法的人，拿去自己用 | 书本道理**不许照搬**，写成「我碰到过 → 我这么做 → 你也能这么用」；每条理论后面必须跟一个朱宝自己的真实案例 |
| 商业观察栏目 | A 篇（服务号「圆圭咨询」·今日商业观察） | 做生意、关心钱往哪走的人 | 每天 1 条近 1-3 天的真实商业新闻 + 朱宝解读：**固定四段**（事儿 → 为什么发生 → 跟你生意有什么关系 3 条 → 金句收尾）；1200-1800 字；必须写一句消息来源 |
| 快讯栏目 | AI 日报贴图（服务号「圆圭咨询」） | 想快速扫一眼当天动态的人 | 保持资讯定位没问题，但**署名必须是朱宝**，栏目名不许冒充作者 |

🔴 **多讲故事（2026-12-15 用户定调）**：用户原话「只有故事是最打动人的，所以以后我们要多讲故事」。**故事是文章主体，不是理论的佐料**——一篇 B 篇讲 2-3 个有血有肉的故事，理论只在结尾点睛。素材主库之外另建故事库 `C:/Users/Administrator/Books/story/`（王德峰哲学课、阿星讲国学、激荡与寻找），轮转节奏调成故事占一半；《激荡与寻找》因时政风险只作人工素材、不自动轮转（见铁律 6）。

🔴 **重要澄清**：主线人群定了，但**标题仍按「泛人群铁律」写**——不许在标题里写「创业者 / 想赚钱的人 / 想学习成长的人」这种词，仍用「你 / 人 / 越…越…的人」全民指代。人群定位体现在「文章讲什么、举什么案例、给什么利益」，不体现在标题标签上。

## 一、开工前的三样配置（Windows 本机真实路径）

| 配置 | 说明 |
|---|---|
| 凭据 | 订阅号：`C:/Users/Administrator/.workbuddy/wechat-oa.env`；服务号：`C:/Users/Administrator/.workbuddy/wechat-oa-service.env`。内容 `WECHAT_APPID=...` / `WECHAT_SECRET=...` / 可选 `WECHAT_AUTHOR=作者名` |
| Logo | 环境变量 `YUANGUI_LOGO` 指向 logo 图片绝对路径（脚本生成封面、贴图时用） |
| 二维码 | 公众号二维码先传素材库换成 `mmbiz.qpic.cn`（服务号 `mmecoa.qpic.cn`）直链，再写进文末模块；两个号的直链已分别写进各自 env 的 `YUANGUI_QR` |
| 文末引导关注语 | 🔴 必须按推送的号写真实号名：订阅号（`wechat-oa.env`）写「朱宝为学日益」，服务号（`wechat-oa-service.env`）写「圆圭咨询」。两个号都不叫「圆圭Ai落地」，这句禁止出现，机检会拦；英文装饰行同步（订阅号 `ZHU BAO · WEI XUE RI YI` / 服务号 `YUAN GUI · ZI XUN`） |

缺哪样先问用户要，不要猜。

🔴 **Python 命令**：本机 `python` / `python3` 是微软商店空壳，跑不了。一律用真实路径 `C:/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe`。

## 二、六条铁律

1. **只进草稿箱。** 禁止任何自动发布、自动群发、定时发布。发布按钮永远由人手动点——只有后台手动发表才能勾「开启群发通知」，让内容推粉丝 + 进历史消息。
2. **时政内容一条都不放。** 领导人姓名、党政机构与职务、政治制度/运动、主权外交、时政政策叙述、帝制，全部不碰。不止过滤素材——标题、正文、配文、贴图文字、封面文字都要过这一条。`extract_epub.py` 的 `SENSITIVE` 是硬红线，不撤。
3. **第一视角原创，原始材料不得露面（用户强制铁律，最高优先级）。** 用户给的原始材料（从书/课程/特训营摘抄的原文、案例、方法论、数字、比喻）只是**给 AI 吃的输入**，不是可搬进文章的成品。**禁止**把原句、原条目、原数字、原比喻原样写进公众号；**禁止**出现「原文摘抄」「摘自XX」「某某讲过」「据某书/某课程」「编译自」「素材整理自」「照抄给你」等任何来源交代或编辑旁白。**禁止**把不属于作者的作品、他人的案例/学员故事挂在作者名下当「我的」。正确做法：读完原始材料 → 内化 → 用朱宝第一人称、自己的话重写，就像朱宝本人在讲给用户听（第一视角 = 「我告诉你的话」）。**旧的「原文优先/保留原句」规则已作废，以本条为准。**
4. **第一人称 = 讲给用户听。** 全文以「就是我在跟你讲」的口吻写：我经历过、我这么看、我建议你怎么做——转述、编译、客观报道口吻一律不要。不得出现「下面这些来自某份资料」「素材整理自某书」这类来源交代或编辑旁白。
5. **🔴 每个观点都要落到一个具体故事或案例上（2026-12-15 新增，最高优先级）。** 这是 33 篇诊断里最集中的硬伤——「亚伯拉罕十二宗罪 / OTO 追销 / GBE 记笔记法」这类书里条目和别人案例通篇罗列，没有一件是朱宝自己经历的。规矩：**讲一条理论，后面必须跟一个「我碰到过 / 我做过 / 我客户」的真实案例；没有自己的案例，这条理论就不写。** 参考正面样板：2025-04 那篇「河北刚哥几万学费嘎嘎收」「我敢喊业绩对赌无条件退款」——有自己的人和事，才有人味。金句卡也要改写成朱宝自己的话。
6. **🔴 多讲故事，故事是主体（2026-12-15 用户定调，最高优先级）。** 用户原话「只有故事是最打动人的，以后我们要多讲故事」。B 篇书库图文不再以「讲理论条目」为主体，改成**故事驱动**：一篇 2-3 个具体故事，每个故事有人物、有处境、有转折、有结果，用朱宝第一视角的话重讲（像「我碰到一个老板…」「我见过一件事…」），讲完接「我怎么看」和「你可以怎么做」。故事素材来自书库/故事库；书里的案例可以讲，但必须内化重讲——**不照抄原句、不写「书里说 / 某某讲过 / 摘自」来源交代、不把别人的作品挂「我」名下**。理论只作故事收尾的点睛，不再通篇罗列条目。

## 三、工作流（每篇文章走一遍）

### Step 1 · 取材选题
- **A 篇（今日商业观察 · 服务号）**：联网搜最近 1-3 天的**商业新闻**（公司/品牌动作、行业与平台规则、跟生意相关的政策与数据），选一条事实清楚、最有解读空间的。旧闻不发。取材三问：谁、发生了什么、数字是多少。**时政红线不碰**（领导人/党政/政治制度/外交军事不写；「时政」只按「时事政策风向、讲对生意的影响」来）。
- **🔴 A 篇固定四段式（2026-12-15 用户定）**：① 事儿（60-100 字说清谁、何时、干了什么、关键数字）② 为什么发生（2-3 句背景）③ 跟你有什么关系（3 条：机会 / 坑 / 马上能做的动作，配朱宝自己或客户一个真实案例）④ 金句收尾。文末注一句「消息来源：XX 报道」（新闻允许、也必须给出来源）。
- **B 篇**：跑 `C:/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe C:/Users/Administrator/.workbuddy/skills/yuangui-wechat__skillhub/scripts/extract_epub.py --next` 取当天素材（自动轮转、台账防重复）。书库两块：主库 `C:/Users/Administrator/Books/`（原 8 本营销/心性书，索引 0-7 不变）、故事库 `C:/Users/Administrator/Books/story/`（新 3 本，索引 8-10，其中《激荡与寻找》索引 9 仅人工、不自动轮转）。轮转节奏已改成每 4 篇 2 篇故事 + 1 营销 + 1 心性（用户「多讲故事」定调）。**取到的原文只是输入素材，要从中提炼出故事**（谁、遇到什么、怎么转折、什么结果）：读懂后必须内化，用朱宝第一视角、自己的话重写；严禁照抄原句/原条目/原数字/原比喻，严禁出现「原文/摘自/某书某课讲到」来源交代，严禁搬用不属于作者的作品和案例（见铁律 3、5）。若书库为空或脚本报「书库为空」，**本篇跳过并在回报里说明**，不编造原文、不用样稿正文顶替；A 篇和贴图照常。
- 选题标准：读者利益前置——学到一个方法、看懂一个趋势、避开一个坑。

### Step 2 · 起标题
- 先读 `references/title-playbook.md`：四大人性支点、8 大公式、六维打分表、红线，以及**顶部「标题方向铁律」**。
- **🔴 反常识为主流（用户 2026-11-26 定调）**：标题靠认知冲突/反差钩人（「不是A是B」「越…越…」「把小事说成值钱事」），**去掉数字仍钩得住才算合格**。数字化标题（"90%的人""3个方法"）只作辅助备选，**不得当主打**。每篇先出 4 个以上反常识候选，数字候选最多 1-2 个。
- **泛人群铁律**：禁用垂直身份词（老板/创业者/营销人/宝妈），改用「你 / 人 / 所有人 / 越…越…的人」和全民处境（努力没结果、白忙、被低估、怕吃亏）。见〇节澄清——主线人群不写进标题。
- 出 5-8 个候选，覆盖 3 种以上公式，按六维打分选最优（"反常识/认知冲突"权重最高），其余留作备选。
- 标题 ≤64 字节（约 21 汉字），15-30 字最佳；标题抛的钩，正文第一段必须接住。同时写 digest（≤54 字符，利益点前置）。

### Step 3 · 写正文
- **字数**：B 篇 1800-2500 字；A 篇「今日商业观察」1200-1800 字（中文字数达标，不够就补自己的案例展开，不许灌水凑字）。B 篇 3-5 个 PART；A 篇按四段式写。至少 1 个自己或客户的真实案例、1-2 个金句卡。
- **开头三段式**：绿框横幅内古文大标题（带出处）→ 身份条 → 亮出观点。
- **🔴 身份条固定写法（写死，不许占位）**：正文身份条一律写「**我是朱宝，做了 8 年营销，只专注做一件事：帮你把自己卖出去**」。禁止出现「我是作者」「作者的XX之路」「作者：」「<你的名字>」等占位或泛称——33 篇里「我是作者」直接发出去是最丢分的硬伤。「8 年」是用户给定实数，不得改。
- **🔴 故事驱动结构（2026-12-15 定，优先于旧的「理论罗列」）**：一篇 2-3 个具体故事，每个故事按「有人物有处境 → 出事有转折 → 结果 → 我怎么看 → 你可以怎么做」写，5-8 句讲完一个；理论只在故事收尾点一句，不单列成条目。开头直接进入第一个故事（身份条之后就是故事），不先铺理论。开头三句内必须出现「我」，且是具体场景，不是口号。见铁律 5、6。
- **文末落款统一（写死）**：署名一律「朱宝」，固定引导语「**朱宝的AI进阶之路·关注一起进步**」。禁止再用「海外 AI 前沿编译」「遇见宝总，遇见财富」「作者的AI进阶之路」等任何其他落款；不许同一句在文末重复两遍。资讯栏目（AI 日报）可保留栏目名，但**署名仍是朱宝**。

### Step 4 · 排版
- 严格按 `references/style-guide.md` 第三节的圆圭绿模板产出完整 HTML（全部内联样式）。
- 版式基准是 `assets/定稿样稿-圆圭绿A篇.html` 和 `-B篇.html`：照搬 DOM 与内联样式，只换文字，不得自行改版式、配色、模块顺序。套版时**不得把身份条改回占位写法**。
- 图片只能用 `mmbiz.qpic.cn`（订阅号）/ `mmecoa.qpic.cn`（服务号）域名。每篇至少 1 张封面 + 2-3 张正文配图，别交文字墙。
- **🔴 正文配图必须用正文专用接口上传（2026-12-15 踩坑定规）**：正文里的 `<img src>` 必须用 `scripts/upload_body_img.py`（走微信 `media/uploadimg` 接口，返回的 URL 带 `from=appmsg`）上传后填入。**严禁**用 `push_draft.py` 里的 `material/add_material`（永久素材接口）拿 URL 当正文配图——那样图在文章里不显示（2026-12-15 那篇就是这么翻车的）。封面仍走 `push_draft.py` 的 `material/add_material`（封面需要 media_id，用它没错）。二维码直链 `YUANGUI_QR` 也应是 `from=appmsg` 的正文图链接。
- 命令示例：`C:/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe C:/Users/Administrator/.workbuddy/skills/yuangui-wechat__skillhub/scripts/upload_body_img.py --env C:/Users/Administrator/.workbuddy/wechat-oa.env --images "C:/Users/Administrator/AppData/Local/Temp/fig0.png" "C:/Users/Administrator/AppData/Local/Temp/fig1.png"`；把输出 JSON 里的 `url` 逐个填进正文 `<img src="...">`（用 http 即可，微信保存时会自动转 https）。
- HTML 存 `C:/Users/Administrator/AppData/Local/Temp/`（Windows 真实路径，别用 `/tmp` 别名——Python 的 glob 不认 `/tmp`，会导致贴图推送找不到图片）。

### Step 4.5 · 🔴 发布前机检（推草稿前必过，命中任一即停，修完再推）

写完 HTML、推草稿之前，**必须**跑一遍机检脚本：

```bash
C:/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe C:/Users/Administrator/.workbuddy/skills/yuangui-wechat__skillhub/scripts/preflight_check.py --html C:/Users/Administrator/AppData/Local/Temp/article_a.html --account service --min-words 1200
# B 篇：同一条命令，html 换成 article_b.html，参数换成 --account sub
```

脚本逐项检查（退出码非 0 就是没过，禁止推送）：
1. 占位符：「我是作者 / 作者的XX之路 / 作者： / 占位 / 待填 / 请填写 / <你的」——命中即拦。
2. 来源交代：「原文摘抄 / 照抄给你 / 摘自 / 据《 / 编译自 / 素材整理自 / 下面这段话」——命中即拦。
3. 身份条：必须含「我是朱宝，做了 8 年营销」，否则拦。
4. 文末落款：必须是朱宝署名 + 「朱宝的AI进阶之路」，含其他落款或重复句即拦。
5. 字数：中文字符数 ≥1800（A 篇商业观察用 `--min-words 1200`，≥1200），不足即拦。
6. 配图：正文 `<img` ≥2 张，不足即拦。

脚本只是第一道网，**脚本过了还要人眼扫一遍**时政词（铁律 2）——领导人姓名、党政机构、主权外交一条都不留。

### Step 5 · 封面与推送
```bash
# 封面（900×383，主题池每天自动轮换，A/B 分族不撞款；不要传 --theme，让它按日期换）
C:/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe C:/Users/Administrator/.workbuddy/skills/yuangui-wechat__skillhub/scripts/make_cover.py --style workbuddy --line1 "主标题行≤10字" --line2 "副标题行" --label "今日商业观察" --badge "商业观察" --out C:/Users/Administrator/AppData/Local/Temp/cover_a.png
C:/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe C:/Users/Administrator/.workbuddy/skills/yuangui-wechat__skillhub/scripts/make_cover.py --style book       --line1 "主标题行≤10字" --line2 "副标题行" --out C:/Users/Administrator/AppData/Local/Temp/cover_b.png

# 推草稿箱（A 篇服务号必须显式 --env 服务号文件，B 篇订阅号用默认）
C:/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe C:/Users/Administrator/.workbuddy/skills/yuangui-wechat__skillhub/scripts/push_draft.py --env C:/Users/Administrator/.workbuddy/wechat-oa-service.env --title "标题" --digest "摘要" --html C:/Users/Administrator/AppData/Local/Temp/article_a.html --cover C:/Users/Administrator/AppData/Local/Temp/cover_a.png
C:/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe C:/Users/Administrator/.workbuddy/skills/yuangui-wechat__skillhub/scripts/push_draft.py --env C:/Users/Administrator/.workbuddy/wechat-oa.env --title "标题" --digest "摘要" --html C:/Users/Administrator/AppData/Local/Temp/article_b.html --cover C:/Users/Administrator/AppData/Local/Temp/cover_b.png
```
封面差异化（2026-12-15 升级为轮换版）：脚本内置多套主题池，按当天日期自动轮换选一套，同一篇型天天换样、不同篇型一眼可分。workbuddy 池偏冷现代、book 池偏暖人文、ai 池深调快讯，每套配色+版式（classic左竖条/frame描边框/split分栏/arc圆弧/watermark水印）都不同。调用时**不要传 `--theme`**，让它按日期自动换；只有用户明确指定某套时才用 `--theme`。绿只作文字/竖条/角标点缀，禁止整块纯品牌绿底；每行文字≤10字，脚本自动缩放保证放得下。**🔴 logo 强制每套必放、统一右下角、不可关闭**（用户 2026-12-15 要求）：15 套全带圆圭标，深底染浅、浅底原色、放大 54px，`--no-logo` 已废弃无效。

### Step 6 · 回报
每篇输出：标题、字数、media_id、后台路径（mp.weixin.qq.com → 内容管理 → 草稿箱）。提示用户人工审排版与内容后再点发布。某一项失败要记录原因并继续其他项，不要整体中断。

## 四、《AI日报》贴图链路

```bash
# 1. 搜当日海外 AI 动态 6 条（避开时政/军事/争议人物；素材不编造，搜不满 6 条就少发并如实说明）
#    按 references/daily-news-template.json 字段写 C:/Users/Administrator/AppData/Local/Temp/daily_news.json
#    字段：topic/title[2]/sub[2]/main_label/main_big/main_title/main_desc[2]/
#          s1_label/s1_big/s1_desc/s2_label/s2_big/s2_desc/tags[3]/quote[2]，一个都不能少
# 2. 生成 6 张竖版贴图（1080×1920，圆圭绿主色+logo，一浅一深交替）
C:/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe C:/Users/Administrator/.workbuddy/skills/yuangui-wechat__skillhub/scripts/make_ai_daily.py --data C:/Users/Administrator/AppData/Local/Temp/daily_news.json --out C:/Users/Administrator/AppData/Local/Temp/AI日报-YYYY-MM-DD --date YYYY.MM.DD
# 3. 推草稿箱（不加 --publish；--images 必须 Windows 真实路径）
C:/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe C:/Users/Administrator/.workbuddy/skills/yuangui-wechat__skillhub/scripts/push_newspic.py --env C:/Users/Administrator/.workbuddy/wechat-oa-service.env --images "C:/Users/Administrator/AppData/Local/Temp/AI日报-YYYY-MM-DD/*.png" --title "AI日报 · YYYY.MM.DD" --content "今日 6 条海外 AI 动态（公开报道整理）。"
```

**技术要点**：
- 贴图 = `article_type: newspic`，`image_info.image_list` 放永久图片素材 media_id，最多 20 张，首图即封面，无需 thumb；正文只支持纯文本。
- **贴图不能和图文合并群发**：微信已关停贴图多图文合并，贴图只能单独发表，但发表不占群发次数、不限条数。
- 素材不编造：搜不到 6 条就少发几条并如实说明；避开时政、军事、争议人物。

## 五、关于「已通知 / 未通知」（理解这一切的钥匙）

- API `freepublish/submit` **没有**「开启群发通知」开关，只能发「未通知」内容 → 不推粉丝、不进历史消息、不被搜一搜收录、不计入数据。
- 后台手动发表时**有**这个开关，勾了就变成「已通知」→ 粉丝收得到、进历史消息、被收录，占当天 1 次群发额度。
- `freepublish/batchget` 只能取到「未通知」内容，已通知的取不到 → 后台发完在 API 列表里「消失」不是失败，是状态变了。
- 结论：**只有后台手动发才能让内容进历史消息**，这正是「推草稿箱 + 人工发布」这套流程的价值。

**订阅号每天能发多少**：订阅号每天 1 次群发，一次最多带 8 篇，两篇图文合并成一次群发；一天只有 1 条内容能开群发通知，其余走「不通知发表」（有永久链接、可转朋友圈、进公众号主页，粉丝收不到推送）；贴图不通知发表不限条数。

## 六、故障排查

| 现象 | 原因与解法 |
|---|---|
| 45110 author size | 先查 `ensure_ascii=False` 是否生效（转义码是假元凶）；真超限就把作者名压到 4 汉字内 |
| 草稿箱标题全是 \uXXXX | JSON 序列化忘了 `ensure_ascii=False`，该稿作废重推 |
| 40007 invalid media_id | 封面缺失或失效，thumb 必填，先跑 make_cover.py |
| 45004 / 45003 | 摘要超 54 字符 / 标题超 64 字节，精简后重推 |
| errcode 40164 | 出口 IP 变了（家宽动态 IP）。`curl -4 -s https://ip.3322.net` 查新 IP，去公众号后台更新 IP 白名单 |
| token 失败 | 检查凭据文件与环境变量 |
| 48001 | 认证或权限异常，查账号类型是否支持该接口 |

## 七、双号防串

默认 A 篇 / 贴图推服务号「圆圭咨询」（`wechat-oa-service.env`），B 篇推订阅号「朱宝为学日益」（`wechat-oa.env`）。**多账号调用必须显式传 `--env`**，否则图会推错号。不同号的草稿箱、素材库、已发表列表相互独立。

## 八、关于自动群发（查实规则，但不建议开）

- 接口 `message/mass/sendall`，`msgtype=mpnews`，`mpnews.media_id` 必须是 `draft/add` 建草稿得到的 media_id，`filter.is_to_all=true`；订阅号每天仅 1 次成功群发。
- 硬门槛：后台若开「群发消息保护/API 群发保护」，群发全用户需管理员扫码确认，拒绝或 30 分钟无响应即失败（40001/40002）。接口无法预探测这个开关。
- 原创校验会卡书库稿：群发前微信与原创库比对，`send_ignore_reprint` 默认 0，命中转载直接停止群发。
- **不可逆**：群发成功后草稿被自动删除、media_id 失效，当天 1 次机会用完，发错无法撤回、无法补发。
- 结论：技术上能做，但不建议开。一天一次不可逆 + 原创校验风险，人工点最后一下更稳。
