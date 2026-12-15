#import "editorial.typ": essay
#essay(
  title: $if(essay-title-text)$$essay-title-text$$else$none$endif$,
  title-id: $if(essay-title-id)$$essay-title-id$$else$none$endif$,
  essay-type: $if(essay-type)$$essay-type$$else$"ESSAY"$endif$,
  short-title: $if(short-title)$$short-title$$else$none$endif$,
  subtitle: $if(subtitle)$$subtitle$$else$none$endif$,
  authors: ($for(author)$[$author$],$endfor$),
  date: $if(date)$[$date$]$else$none$endif$,
  abstract: $if(abstract)$$abstract$$else$none$endif$,
  language: $if(essay-language)$$essay-language$$else$"zh-CN"$endif$,
  [
$body$
  ],
)
