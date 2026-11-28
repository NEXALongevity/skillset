---
name: china-payment-readiness
description: Plan how visitors to mainland China can pay for hotels, transport, meals and shopping with overseas cards, wallets or cash. Use before travel or when card binding, QR payment or verification fails.
metadata:
  version: 0.1.0
  stage: travel
  owner: NEXA Longevity
  reviewed_by: "Codex (source and scope review)"
  reviewed_on: "2026-11-29"
  languages: [zh, en]
  license: CC-BY-4.0
  author: NEXA Longevity
---

# 来华支付准备 · Payment Readiness for Visitors to China

## 用途 · Purpose

按目的地、手里的境外卡或钱包和付款场景，给来中国大陆的访客一份主用方案、备用方案、行前清单和付款失败排查步骤。

Build a primary and backup payment plan, a pre-trip checklist, and recovery steps for visitors to mainland China, based on where they are going, what payment tools they have, and what they need to pay for.

## 何时使用 · When to use

- 第一次来华，想知道没有大陆手机号或银行卡能否准备支付。Use before a trip when you only have overseas payment tools or a non-mainland mobile number.
- 想用常用钱包、绑定境外卡、预备酒店押金或确认当地交通支付。Use to assess an existing wallet, link an overseas card, or prepare for a hotel deposit or local transit.
- 绑卡失败、收不到验证码、商户码不兼容，或交易状态不明。Use when setup or payment fails, or the transaction status is unclear.

## 输入 · Inputs

| 字段 Field | 说明 Description |
|---|---|
| destination | 城市及行程日期 / Cities and travel dates |
| payment tools | 卡组织及发卡地区、已有钱包、是否愿意装新 App / Card network and issuance region, existing wallets and willingness to install a new app |
| phone access | 境外手机号能否在目的地收验证码，是否有数据连接 / Ability to receive verification texts and get mobile data |
| scenarios | 餐饮购物、机场接驳、公共交通、酒店押金、紧急备用 / Meals and shopping, airport transfers, transit, hotel deposits and emergency backup |
| payment state | 行前准备，或已遇到的错误提示、交易状态 / Planning stage or a redacted error and transaction status |

信息不足时先给通用准备清单，只追问影响主备方案的条件。Use a provisional checklist when details are missing. Ask only for information that changes the plan.

## 步骤 · Steps

1. **按场景选方案 / Match methods to use cases.** 分别检查餐饮购物、机场接驳、当地交通和酒店押金。优先确认已有境外钱包是否支持目标场景，再考虑支付宝或微信绑定符合条件的境外卡、旅行钱包、实体卡或人民币现金。酒店要确认是否接受对应卡种及押金预授权。Check each use case separately. Start with the visitor's current wallet, then consider Alipay or WeChat Pay with an eligible overseas card, a travel wallet, a physical card or RMB cash. Ask the hotel about card acceptance and deposit pre-authorisation.
2. **核验并标状态 / Verify and label.** 依据下方官方入口，在能联网时核对钱包或卡的适用性、费率与限额，以及目的地交通或商户受理情况。标记「渠道有公开依据」「本人或商户待确认」「用户已实测」，有来源时给链接和核验日期。联网不可用时给用户核验入口，具体条件标为待确认。Check first-party sources where available, then label each method as officially documented, account or merchant confirmation pending, or user-tested. Include source and date for what was checked. Direct the user to the official source when live verification is unavailable.
3. **准备一个独立备用 / Prepare an independent backup.** 出发前完成可做的设置，确认原手机号接收银行验证码的能力和落地上网安排。备用尽量覆盖手机没电、同一张卡被拒等情况，例如另一张实体卡或人民币零钱。到达后在接受该方式的商户做一笔小额测试。Prepare setup and connectivity before travel. Pick a fallback that works if the phone or the same funding card fails, and test a small purchase after arrival.
4. **先查交易状态 / Check transaction status first.** 如状态待定、已扣款或银行卡已有预授权，先向商户、App 或银行确认结果，再决定是否重试。明确未扣款且失败时，按原因检查网络、验证码、卡片、商户码或限额，必要时改用备用方式。If pending, debited or pre-authorised, confirm the transaction outcome before retrying. For a confirmed failure without a charge, check connectivity, verification, card, merchant code and limits, then use the backup if needed.
5. **医院付款另行确认 / Route hospital payments.** 涉及医院押金、治疗款、跨境汇款或保险时，使用 [跨境支付与保险理赔 / Cross-border Payment & Insurance Claims](https://skills.nxlongevity.com/skills/payment-insurance-claims.html) 核对院方书面指引。A successful retail payment establishes only that the tested payment worked.

## 输出格式 · Output format

```
【按场景的主备方案 / Primary and backup by use case】
| 场景 / Use case | 主用 / Primary | 备用 / Backup | 状态与需核对项 / Status and checks |
【出发前 / Before departure】☐ …（附核验入口 / where to check）
【落地测试 / Arrival test】…
【付款失败 / If payment fails】…
【来源与核验日期 / Sources and dates checked】…
```

## 官方核验入口 · Official sources

- [中国政府网入境生活指南 / China government guide](https://english.www.gov.cn/2025special/bizexpatsinchina2025/) — 外卡绑定、境外钱包、实体卡、现金与 ATM / Overseas card linking, overseas wallets, cards, cash and ATMs.
- [北京市政府旅行钱包说明 / Beijing government Travel Wallet announcement](https://www.beijing.gov.cn/ywdt/gzdt/202604/t20260429_4621961.html) — 支付宝旅行钱包的官方发布 / Official announcement for Alipay Travel Wallet.
- [银联国际 Nihao China / UnionPay International Nihao China](https://www.unionpayintl.com/ZT/en/NHCAPP/) — 独立的银联访客 App 及其开通方式 / The separate UnionPay visitor app and its setup.
- 资料入口于 2026-11-29 核对。实际使用条件请查用户的 App、发卡行和目标商户。Reference pages checked 2026-11-29. Confirm actual eligibility and acceptance with the app, issuer and merchant.

## 边界与禁止事项 · Boundaries

- 仅规划和核对流程。卡号、证件图像、密码和验证码由用户自行在官方渠道处理。Plan and explain. The user handles card details, ID images, passwords and verification codes on official channels.
- 费率、汇率、限额、地区或商户支持以当次核验结果为准。遇到限额使用官方认可的付款渠道。Use current verified terms for fees, FX, limits and acceptance. If a limit applies, use an authorised alternative.

## 医学声明 · Disclaimer

此 Skill 用于来华日常支付准备，费用、可用性及到账状态由支付机构或商户确认。This Skill supports everyday payment preparation. Payment providers and merchants confirm costs, availability and transaction status.

---
© NEXA Longevity · CC BY 4.0 · https://skills.nxlongevity.com
