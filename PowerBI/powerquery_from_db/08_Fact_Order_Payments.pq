// Query Name: Fact_Order_Payments
let
    Source = fnLoadSource("order_payments"),
    Typed = Table.TransformColumnTypes(Source, {
        {"order_id", type text},
        {"payment_sequence", Int64.Type},
        {"payment_type", type text},
        {"installments", Int64.Type},
        {"payment_value", type number}
    }, "en-US"),
    TranslatedBoleto = Table.ReplaceValue(Typed, "boleto", "bank_slip", Replacer.ReplaceValue, {"payment_type"}),
    AddedLabel = Table.AddColumn(TranslatedBoleto, "payment_type_label", each Text.Proper(Text.Replace([payment_type], "_", " ")), type text),
    AddedVoucherVal = Table.AddColumn(AddedLabel, "voucher_payment_brl", each if [payment_type] = "voucher" then [payment_value] else 0, type number),
    AddedNetVal = Table.AddColumn(AddedVoucherVal, "non_voucher_payment_brl", each if [payment_type] <> "voucher" then [payment_value] else 0, type number)
in
    AddedNetVal
