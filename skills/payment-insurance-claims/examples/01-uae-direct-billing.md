# 示例 1：保险直付待确认 · Direct billing pending

> 虚构病例 / Fictional case

## 输入 · Input

- 一位患者已收到医院估算，保险方尚未发书面预授权或担保函。A patient has a hospital estimate, and the insurer has not provided written authorisation or a guarantee of payment.

## 输出 · Output

- **保险 / Insurance.** 状态为待确认。请保险方在入院前确认直付范围、除外费用和自付部分。Mark direct billing pending. Ask the insurer to confirm coverage, exclusions and patient share before admission.
- **自费备用 / Self-pay backup.** 请医院书面确认押金、收款方、币种、到账时限和兜底方式。患者在明确自付责任后选择是否启用。Ask the hospital for the deposit, payee, currency, incoming payment deadline and fallback. The patient decides after confirming liability.
- **出院 / Discharge.** 向收费处索取分项账单和正式凭证，按保单要求准备材料。Collect the itemised bill and receipts and prepare insurer-required documents.
