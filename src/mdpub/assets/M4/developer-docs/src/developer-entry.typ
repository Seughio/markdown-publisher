#import "developer.typ": publish
#import "common.typ": url-display
#publish(
  title: $if(developer-title)$$developer-title$$else$none$endif$,
  subtitle: $if(developer-subtitle)$$developer-subtitle$$else$none$endif$,
  authors: ($for(author)$[$author$],$endfor$),
  date: $if(date)$[$date$]$else$none$endif$,
  short-title: $if(developer-short-title)$$developer-short-title$$else$none$endif$,
  document-kind: $if(developer-kind)$$developer-kind$$else$"TECHNICAL DOCUMENTATION"$endif$,
  components => [
$body$
  ],
)
