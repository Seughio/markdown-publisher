
#import "technical.typ": publish
#import "common.typ": url-display
#let horizontalrule = line(length: 100%, stroke: .5pt)
#publish(
  layout: sys.inputs.layout,
  paper: sys.inputs.paper,
  title: $if(title)$[$title$]$else$none$endif$,
  title-id: $if(report-title-id)$$report-title-id$$else$none$endif$,
  title-text: $if(report-title-text)$$report-title-text$$else$""$endif$,
  short-title: $if(short-title)$$short-title$$else$none$endif$,
  report-id: $if(report-id)$$report-id$$else$none$endif$,
  revision: $if(revision)$$revision$$else$none$endif$,
  category: $if(report-category)$[$report-category$]$else$[技术报告]$endif$,
  report-meta: $if(dds-meta)$$dds-meta$$else$()$endif$,
  evidence-legend: $if(dds-evidence)$$dds-evidence$$else$false$endif$,
  edition: $if(report-edition)$$report-edition$$else$none$endif$,
  title-aux: $if(title-aux)$$title-aux$$else$none$endif$,
  subtitle: $if(subtitle)$[$subtitle$]$else$none$endif$,
  authors: ($for(author)$[$author$],$endfor$),
  date: $if(date)$[$date$]$else$none$endif$,
  abstract: $if(abstract)$[$abstract$]$else$none$endif$,
  lang: $report-language$,
  components => [
$body$
  ],
)
