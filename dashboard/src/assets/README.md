# Dashboard image assets

Images and fonts imported by the Vue components and `styles.css` (bundled by Vite at
build time, so they are served from `/assets` on our own origin).

- `cake.svg`: the slice cake, traced from the logo. The header, the sign-in page, the
  privacy note and the signing-out and saving screens use it.
- `aws-mark.svg`: the AWS mark, beside the AWS bill, the findings and the connect form.
- `fonts/`: Dela Gothic One, Instrument Sans and Plus Jakarta Sans (all SIL Open Font
  License), the same files as `website/fonts/`.

The GitHub and model provider marks are paths in `src/marks.js`, drawn by
`components/Icon.vue`.
