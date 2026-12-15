# Seed media placeholders

The curated project drafts refer to one photo for each of their four updates.
The photo files are intentionally not fabricated or hot-linked: add team-approved
free-license photos under the exact paths referenced by `../projects.json`.

Before seeding, add a `credits.json` entry for every photo path, for example:

```json
{
  "assets/photos/split-keyboard-01.jpg": {
    "source_url": "https://example.org/photo-page",
    "creator": "Photographer name",
    "license": "License name and version"
  }
}
```

Keep the original source page, creator, and license details accurate. The seed
command validates the local file and its credit entry, then uploads the photo
through the backend's signed R2 upload and image-processing path. It refuses to
seed when a photo or attribution is missing.

Avatars are generated locally as initials; they do not need external photo
credits. Downloadable Markdown build notes are generated from the curated JSON.
