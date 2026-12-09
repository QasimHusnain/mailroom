# Rules for every Safe Plumbing and Heating Ltd newsletter issue

An issue file must:

1. Start with a line `Subject: ...` of 50 characters or fewer.
2. Have `Preview: ...` as line 2, straight after the Subject line, with no
   blank line between them. It is 90 characters or fewer. Only the text after
   `Preview:` counts (spaces at its two ends are not counted).
3. Greet the reader with `{{first_name}}` in the greeting line: the first
   non-blank line after the Preview line that is not a footer line
   (e.g. `Hi {{first_name}},`).
4. Be about heating only: boiler installation, boiler servicing and repair,
   central heating systems, radiators, and the pipework a heating system needs.
5. Never contain the words `toilet`, `tap` or `drain`, in the subject, preview
   or body, in capitals or small letters.
6. Have exactly one link in the whole issue (subject, preview, body and
   footer together), written as `[Button text](https://...)`.
   The button text names one heating action, e.g. `Book your boiler service`.
   A `[text](http://...)` link still counts as a link, and is also a problem
   because it is not `https://`.
7. Name no person. The only name in the issue is `Safe Plumbing and Heating Ltd`
   (the `{{first_name}}` placeholder is the one exception).
8. End with the sign-off `Safe Plumbing and Heating Ltd`, then this two-line
   footer as plain text:
   - a line that starts `You're getting this because you are a Safe Plumbing and Heating Ltd customer`
   - a line that contains `Unsubscribe: {{unsubscribe_url}}`

   Only blank lines may sit between the sign-off and the footer. The two footer
   lines come last, in that order, with no blank line between them (blank lines
   after the footer are fine).
