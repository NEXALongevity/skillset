# Medical Terminology Dictionary | Care 源方交接

**1.2.0 候选，禁止上线和再分发。** 1.1.0 保留于原提交 7a0b55845aa509a8c06cdc03fb201e39f8762ba7，不覆盖，不回退发布。当前移除未放行的对照、改编、草案、临床映射与导出。不从旧版、其他词汇表或历史产物补齐。保留 28 条项目标记词、9 种语言；项目标记不是原创或权利证明。

- 技术结论：只供内部审查。普通构建关闭；内部预览仅在空目录运行 python3 scripts/build_terminology.py --review-only PATH 。无外部运行依赖（Python 3 标准库和浏览器原生 JS），只读本地 JSON。预览包不作为发布物。
- 审核记录见 review.json，按版本、词条、语种及标签/别名内容摘要关联。未见可复用签审的标为 pending，不代表已签或认定不合格。后续由原流程负责人核对创作来源、贡献授权、临床和各语种审校证据，复用可验证旧记录，未签不得改为 approved。
- 署名：Based on NEXA Medical Travel Skills by NEXA Longevity (nxlongevity.com)。沿用 NOTICE、LICENSE（代码 Apache-2.0）、LICENSE-CONTENT（已确认原创内容 CC BY 4.0）。不延伸至第三方材料，不证明候选标签可再分发。
