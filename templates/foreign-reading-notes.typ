#import "@preview/deixis:0.1.1": *
#import "extensions.typ": *

#let data = json(sys.inputs.at("data"))
#let page-background = if data.style == "clean" { none } else { frn-paper-background }
#let note-font = if data.style == "clean" {
  ("Noto Sans SC", "Microsoft YaHei")
} else if data.style == "handwritten" {
  ("STXingkai", "STKaiti", "KaiTi", "Noto Sans SC")
} else {
  ("KaiTi", "STKaiti", "Noto Sans SC")
}

#set page(
  paper: "a4",
  margin: (left: 40mm, right: 40mm, top: 12mm, bottom: 12mm),
  background: page-background,
  header: context [
    #set text(font: ("Noto Sans SC", "Microsoft YaHei"), size: 6.8pt, fill: rgb("#7A8491"))
    #data.title
    #h(1fr)
    外刊 AI 精读 · #counter(page).display("1")
  ],
  footer: context [
    #set text(font: ("Noto Sans SC", "Microsoft YaHei"), size: 6.2pt, fill: rgb("#A2A9B2"))
    #h(1fr)
    #frn-signature(data.signature)
  ],
)
#set text(font: ("Times New Roman", "Noto Serif SC", "SimSun"), size: 9pt, fill: rgb("#202735"))
#set par(justify: true, leading: 0.48em)
#show: deixis-setup-notes

#let note-body(annotation) = {
  let color = frn-color(annotation.type)
  set text(font: note-font, size: 6.5pt, fill: color.darken(25%))
  text(weight: "bold")[#frn-label(annotation.type)]
  h(2pt)
  annotation.note
}

#let annotated-text(paragraph) = {
  let cursor = 0
  let annotations = paragraph.annotations.sorted(key: item => item.start)
  for annotation in annotations {
    if annotation.typst_start > cursor {
      text(paragraph.original.slice(cursor, annotation.typst_start))
    }
    let color = frn-color(annotation.type)
    let note-side = if annotation.side == "left" { left } else { right }
    deixis-margin-note(
      marker: "",
      inline-mode: frn-inline-mode(annotation.type),
      side: note-side,
      side-strategy: "strict",
      width: 92%,
      stroke: (rest: color, link: stroke(paint: color.transparentize(28%), thickness: 0.5pt)),
      fill: (mark: color.transparentize(72%), body: color.transparentize(94%)),
      radius: 3pt,
      link: "curve",
      link-marks: "body",
      mark-align-strictness: "loose",
      spillover: true,
      container-func: frn-note-container,
    )[
      #text(paragraph.original.slice(annotation.typst_start, annotation.typst_end))
    ][
      #note-body(annotation)
    ]
    cursor = annotation.typst_end
  }
  if cursor < paragraph.original.len() {
    text(paragraph.original.slice(cursor, paragraph.original.len()))
  }
}

#let paragraph-card(paragraph, index) = block(
  breakable: true,
  above: 2.5pt,
  below: 2.5pt,
)[
  #set par(first-line-indent: 0pt)
  #grid(
    columns: (auto, 1fr),
    column-gutter: 5pt,
    align: top,
    text(font: ("Noto Sans SC", "Microsoft YaHei"), size: 6.7pt, weight: "bold", fill: rgb("#6C7786"))[P#index],
    [#annotated-text(paragraph)],
  )
  #v(2pt)
  #block(
    width: 100%,
    inset: (left: 6pt, right: 4pt, top: 3pt, bottom: 3pt),
    radius: 3pt,
    stroke: (left: 1.4pt + rgb("#79A6D2")),
    fill: rgb("#F5F8FB"),
  )[
    #set text(font: ("Noto Serif SC", "SimSun"), size: 7.3pt, fill: rgb("#3B4B5D"))
    #paragraph.translation
  ]
  #v(1.5pt)
  #set text(font: ("KaiTi", "STKaiti", "Noto Sans SC"), size: 6.4pt, fill: rgb("#6A7480"))
  #text(fill: rgb("#35A25D"), weight: "bold")[段落作用] #paragraph.role
  #h(8pt)
  #text(fill: rgb("#4D77C8"), weight: "bold")[逻辑] #paragraph.logic
]

#for (page-index, page-data) in data.pages.enumerate() {
  // Python only creates a new section for an explicit page_break_before.
  // Physical pagination is otherwise decided here from actual rendered height.
  if page-index > 0 { pagebreak() }

  if page-index == 0 {
    align(center)[
      #text(font: ("Noto Sans SC", "Microsoft YaHei"), size: 15pt, weight: "bold", fill: rgb("#26364A"))[#data.title]
    ]
    v(3pt)
  }

  for (paragraph-index, paragraph) in page-data.paragraphs.enumerate() {
    paragraph-card(paragraph, data.rendered_paragraph_ids.position(id => id == paragraph.id) + 1)
  }

  if page-index == data.pages.len() - 1 and not data.is_sample {
    v(5pt)
    frn-summary-box("全文回看", (
      (label: "中心思想", value: data.global_summary.main_idea),
      (label: "结构", value: data.global_summary.structure),
      (label: "作者态度", value: data.global_summary.author_attitude),
      (label: "思考", value: data.global_summary.reflection),
    ))
  }
}
