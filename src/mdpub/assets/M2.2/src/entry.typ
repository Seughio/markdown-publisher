#import "academic.typ": publish
#let horizontalrule = line(length: 30%)
#publish(
  layout: sys.inputs.layout,
  paper: sys.inputs.paper,
  sidenotes: sys.inputs.sidenotes,
  major: $notes-major$,
  title: $if(notes-title)$[$notes-title$]$else$none$endif$,
  title-id: $if(notes-title-id)$$notes-title-id$$else$none$endif$,
  title-text: $if(notes-title-text)$$notes-title-text$$else$none$endif$,
  short-title: $if(short-title)$[$short-title$]$else$none$endif$,
  subtitle: $if(subtitle)$[$subtitle$]$else$none$endif$,
  authors: ($for(author)$[$author$],$endfor$),
  author-names: ($for(notes-author-names)$$notes-author-names$,$endfor$),
  date: $if(date)$[$date$]$else$none$endif$,
  eyebrow: $if(eyebrow)$[$eyebrow$]$else$none$endif$,
  abstract: $if(abstract)$[$abstract$]$else$none$endif$,
  keywords: ($for(notes-keywords)$$notes-keywords$,$endfor$),
  language: $notes-language$,
  components => [
$body$
  ],
)
