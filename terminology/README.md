# Medical Terminology Dictionary | Care 交接

Care 负责官网路径、评审和发布。建议官网 /terminology/，路径未定。Skillset 和 China 共用 shared/medical-terminology.json，不分叉维护。此模块不自动发布。

从仓库根目录运行（Python 3，无第三方依赖）：

    python3 scripts/build_terminology.py build/terminology
    python3 -m http.server 8080 --bind 127.0.0.1 --directory build
    # http://127.0.0.1:8080/terminology/

仅发布生成的目录，保留尾斜线。HTML、JSON 以 UTF-8 和正确 MIME 提供，禁止上传患者资料。页面只在浏览器本地搜索。官网使用严格 CSP 时为内联脚本和样式配置哈希。跨域读取只为公开 JSON 启用无凭据 GET。

- /terminology/dictionary.json 为最新；生产接入锁定 /terminology/dictionary-1.1.0.json 或固定 Git 提交。保留历次文件，禁止同版本替换。升级先审来源、草案状态、第三方授权及复核日期，再改 history、版本并提 PR，客户端分别验收后升级。
- 离线调用 python3 scripts/terminology.py 三甲 en，结果为 CN-3A / Grade A Tertiary Hospital，项目用语。页面可模糊检索，程序仅允许唯一精确匹配，review 时保留原文并送审。临床编码保留 system/version/code/display，不从症状推断编码。规则见 skills/medical-terminology/SKILL.md。
- 发布验收：匿名打开首页、搜索三甲、切换语言、下载 JSON，与源文件对比 SHA-256。检查缺词及编码版本不匹配返回 review。回滚只调整首页与最新指针，保留已发版本。
- 遵循根目录 NOTICE、LICENSE 和 LICENSE-CONTENT。代码 Apache-2.0，原创内容 CC BY 4.0；引用标准、WHO 等第三方内容不随本项目重新授权。
