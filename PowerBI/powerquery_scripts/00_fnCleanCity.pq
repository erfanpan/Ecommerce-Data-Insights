// Query Name: fnCleanCity
// Fast city normalizer: skips accent-replacement loop for pure-ASCII strings.
(txt as nullable text) as nullable text =>
let
    s0 = if txt = null then null else Text.Lower(Text.Trim(txt)),
    isAscii = if s0 = null then true else (Text.Length(s0) = Binary.Length(Text.ToBinary(s0, TextEncoding.Utf8))),
    pairs = {
        {"á","a"},{"à","a"},{"â","a"},{"ã","a"},{"ä","a"},
        {"é","e"},{"è","e"},{"ê","e"},{"ë","e"},
        {"í","i"},{"ì","i"},{"î","i"},{"ï","i"},
        {"ó","o"},{"ò","o"},{"ô","o"},{"õ","o"},{"ö","o"},
        {"ú","u"},{"ù","u"},{"û","u"},{"ü","u"},
        {"ç","c"},{"ñ","n"},{"´","'"},{"`","'"}
    },
    s1 = if s0 = null then null else if isAscii then s0 else List.Accumulate(pairs, s0, (state, p) => Text.Replace(state, p{0}, p{1})),
    beforeParen = if s1 = null then null else Text.BeforeDelimiter(s1, "("),
    beforeSlash = if beforeParen = null then null else Text.BeforeDelimiter(beforeParen, "/"),
    beforeBack  = if beforeSlash = null then null else Text.BeforeDelimiter(beforeSlash, "\"),
    beforeComma = if beforeBack = null then null else Text.BeforeDelimiter(beforeBack, ","),
    trimmed     = if beforeComma = null then null else Text.Trim(beforeComma),
    titled      = if trimmed = null or trimmed = "" then null else Text.Proper(trimmed)
in
    titled
