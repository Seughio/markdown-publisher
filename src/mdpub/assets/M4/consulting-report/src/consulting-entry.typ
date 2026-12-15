#import "consulting.typ": report
#import "common.typ": url-display
#report(
  title: $if(consulting-title-text)$$consulting-title-text$$else$none$endif$,
  title-id: $if(consulting-title-id)$$consulting-title-id$$else$none$endif$,
  short-title: $if(short-title)$$short-title$$else$none$endif$,
  report-id: $if(report-id)$$report-id$$else$none$endif$,
  category: $if(report-category)$$report-category$$else$[研究简报]$endif$,
  series: $if(report-series)$$report-series$$else$[INSIGHT REPORT]$endif$,
  subtitle: $if(subtitle)$$subtitle$$else$none$endif$,
  authors: ($for(author)$[$author$],$endfor$),
  organization: $if(organization)$$organization$$else$none$endif$,
  date: $if(date)$[$date$]$else$none$endif$,
  abstract: $if(abstract)$[$abstract$]$else$none$endif$,
  confidentiality: $if(confidentiality)$$confidentiality$$else$[研究资料]$endif$,
  language: $if(consulting-language)$$consulting-language$$else$"zh-CN"$endif$,
  components => [
$body$
  ],
)
