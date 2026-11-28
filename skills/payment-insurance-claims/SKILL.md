---
name: payment-insurance-claims
description: Prepare a written payment plan for medical care in China, including hospital deposits, family payers and refunds, and assemble the checklist for insurer direct billing or reimbursement. Use before admission and discharge.
metadata:
  version: 0.2.0
  stage: travel
  owner: NEXA Longevity
  reviewed_by: "Codex (source and scope review)"
  reviewed_on: "2026-11-29"
  languages: [zh, en]
  license: CC-BY-4.0
  author: NEXA Longevity
---

# 跨境支付与保险理赔 · Cross-border Payment & Insurance Claims

## 用途 · Purpose

为来华患者和协调员生成一份双语付款确认单，覆盖医院押金、补缴、出院清算、保险直付或垫付，以及理赔和退款。

Build a bilingual payment confirmation sheet for patients and coordinators, covering hospital deposits, additional payments, discharge settlement, direct billing or self-pay, and claims and refunds.

## 何时使用 · When to use

- 入院前准备医院预交款、跨境汇款或家属代付。Use before admission when confirming a deposit, a transfer or a third-party payer.
- 保险直付尚待审批，或需准备出院结算、退款和事后理赔。Use for pending direct billing, discharge settlement, refunds or reimbursement.

## 输入 · Inputs

| 字段 Field | 说明 Description |
|---|---|
| hospital | 医院、院区及书面付款指引（如有） / Hospital, campus and written payment instructions, if available |
| payer | 自费、家属代付、保险或机构付款 / Patient, family member, insurer or organisation |
| quote | 医院分项估算、币种、到期时间及付款节点（如有） / Itemised estimate, currency, expiry and due dates, if available |
| insurer | 保险方、预授权与直付书面状态，保单号无需提供 / Insurer and status of written authorisation and direct billing, without policy number |
| service fee | NEXA 服务费及已确认条款（如适用） / NEXA service fee and confirmed terms, if applicable |

## 步骤 · Steps

1. **先分清收款方 / Identify each payee.** 把医院诊疗费、NEXA 自有服务费（如适用）和旅途支出分列。医院费用按书面指引办理。日常支出参见 [来华支付准备 / Payment Readiness for Visitors to China](https://skills.nxlongevity.com/skills/china-payment-readiness.html)。Separate hospital charges, NEXA service fees if applicable, and everyday spending. Confirm the hospital's payment instructions in writing.
2. **核对付款节点 / Confirm payment milestones.** 向医院国际部或收费处核对首笔预交、可能补缴、清算与退款。列出官方收款方、币种、到期日、主备渠道、代付材料、费用承担和入账凭证。金额或付款条件未确认时标为待核实。For deposits, additional charges, final settlement and refunds, record confirmed payee, currency, due date, primary and backup channels, third-party payer documents, fees and proof of receipt. Label unverified details.
3. **核对汇款与失败处理 / Verify transfers and failures.** 对首次汇款或变更的收款信息，使用已公开的院方电话独立复核。交易状态不明先查是否已扣款或到账，再决定下一步。Verify new or changed bank details through a published hospital number. Check pending transactions before retrying.
4. **确认保险 / Confirm insurance.** 向保险方书面确认预授权、担保函、直付范围、自付项及报案期限。直付待批时列出自费备用及启用条件。Confirm pre-authorisation, guarantee of payment, covered items, patient share and deadlines in writing. Prepare a conditional self-pay backup while direct billing is pending.
5. **结算、理赔与退款 / Prepare settlement, claims and refunds.** 向院方核对分项费用单、正式票据、付款凭证及预交款余额处理。按保单要求准备出院小结、诊断、检查和处方；需翻译时用 `medical-record-translation`，跨境传输前用 `compliance-check`。Confirm bills, receipts, proof of payment and unused deposit handling. Assemble clinical documents required by the insurer and check consent before transferring records.

## 输出格式 · Output format

```
【付款确认单 / Payment confirmation sheet】
| 阶段 / Milestone | 收款方 / Payee | 金额币种 / Amount and currency | 何时付 / Due | 主备方式 / Primary and backup | 状态 / Status |
【保险 / Insurance】直付或垫付、未决项和自付责任 / Billing route, pending items and patient share
【票据与退款 / Receipts and refunds】凭证、责任方、退款渠道与预计时间 / Documents, owner, channel and timing
【待办 / To confirm】事项、向谁确认、何时确认 / Question, owner and due date
```

## 边界与禁止事项 · Boundaries

- 仅整理流程和确认项。付款、退款与承保由院方、服务提供方或保险方确认。Provide workflow support. Providers and insurers confirm payments, refunds or coverage.
- 卡号、密码、验证码、保单号或病历不得进入公开 Skill 示例或公开 MCP。Keep sensitive payment and clinical details out of public examples and MCP.
- 费率、限额和汇率以银行与支付机构当次口径为准。保留原始票据和诊断文件。Check current provider terms and preserve original receipts and clinical documents.

## 医学声明 · Disclaimer

本 Skill 提供付款和理赔流程支持。This Skill supports payment and insurance workflows. Relevant providers confirm payment and coverage decisions.

---
© NEXA Longevity · CC BY 4.0 · https://skills.nxlongevity.com
