// Query Name: Fact_Order_Payments
// Depends on: pProjectRoot
let
    Source = Csv.Document(
        File.Contents(pProjectRoot & "\raw data\olist\olist_order_payments_dataset.csv"),
        [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Renamed = Table.RenameColumns(Promoted, {
        {"payment_sequential", "payment_sequence"},
        {"payment_installments", "installments"}
    }),
    Typed = Table.TransformColumnTypes(Renamed, {
        {"order_id", type text},
        {"payment_sequence", Int64.Type},
        {"payment_type", type text},
        {"installments", Int64.Type},
        {"payment_value", type number}
    }, "en-US"),
    TranslatedBoleto = Table.ReplaceValue(Typed, "boleto", "bank_slip", Replacer.ReplaceValue, {"payment_type"}),
    AddedLabel = Table.AddColumn(
        TranslatedBoleto,
        "payment_type_label",
        each Text.Proper(Text.Replace([payment_type], "_", " ")),
        type text
    ),
    AddedVoucherVal = Table.AddColumn(
        AddedLabel,
        "voucher_payment_brl",
        each if [payment_type] = "voucher" then [payment_value] else 0,
        type number
    ),
    AddedNetVal = Table.AddColumn(
        AddedVoucherVal,
        "non_voucher_payment_brl",
        each if [payment_type] <> "voucher" then [payment_value] else 0,
        type number
    )
in
    AddedNetVal
