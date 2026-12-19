// Local visual extensions only; note positioning and connectors stay in Deixis.

#let frn-palette = (
  difficult_word: rgb("#16A39A"),
  uncommon_sense: rgb("#7165C6"),
  collocation: rgb("#D39B13"),
  expression: rgb("#E06B72"),
  grammar: rgb("#C85BAA"),
  sentence_structure: rgb("#4D77C8"),
  logic: rgb("#35A25D"),
)

#let frn-color(kind) = frn-palette.at(kind, default: rgb("#596273"))

#let frn-label(kind) = (
  difficult_word: "难词",
  uncommon_sense: "熟词僻义",
  collocation: "搭配",
  expression: "表达",
  grammar: "语法",
  sentence_structure: "句子主干",
  logic: "逻辑",
).at(kind, default: "批注")

#let frn-inline-mode(kind) = if kind == "grammar" {
  "underline"
} else if kind == "logic" {
  "parentheses"
} else {
  "highlight"
}

#let frn-note-container(body, fill: none, stroke: none, radius: 4pt, ..args) = block(
  width: 100%,
  inset: (x: 3pt, y: 2pt),
  radius: radius,
  fill: fill,
  stroke: stroke,
)[#body]

#let frn-paper-background = context {
  place(top + left, dx: 38mm, dy: 8mm, line(start: (0pt, 0pt), end: (0pt, 281mm), stroke: 0.45pt + rgb("#E9B9BD")))
  place(top + right, dx: -38mm, dy: 8mm, line(start: (0pt, 0pt), end: (0pt, 281mm), stroke: 0.45pt + rgb("#E9B9BD")))
  for y in range(22, 288, step: 8) {
    place(top + left, dx: 40mm, dy: y * 1mm, line(length: 130mm, stroke: 0.25pt + rgb("#E8EDF2")))
  }
}

#let frn-summary-box(title, rows, accent: rgb("#D85A64")) = block(
  width: 100%,
  inset: 7pt,
  radius: 5pt,
  stroke: 0.8pt + accent,
  fill: accent.transparentize(96%),
)[
  #set text(font: ("KaiTi", "STKaiti", "Noto Sans SC"), size: 7.3pt, fill: rgb("#28323F"))
  #text(weight: "bold", fill: accent)[#title]
  #v(2pt)
  #for row in rows [
    #text(weight: "bold", fill: accent)[#row.at("label")：]
    #row.at("value")
    #linebreak()
  ]
]

#let frn-signature(signature) = text(
  font: ("Noto Sans SC", "Microsoft YaHei"),
  size: 6.8pt,
  weight: "medium",
  fill: rgb("#6C7786"),
)[#signature]
