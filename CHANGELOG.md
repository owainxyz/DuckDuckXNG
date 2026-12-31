# Changelog

## 0.8.3

- Security: SVG icons from other sites are no longer served, since an SVG can run scripts on your search page's address. Sites with only an SVG icon get another icon or a coloured letter.
- Security: the icon fetcher refuses local and private addresses, including through redirects.

## 0.8.2

- CPU-only models keep one context size, so they no longer reload between answers and chat.
- `/assist` is limited to 30 requests a minute per visitor when it's behind Cloudflare.
- Image searches no longer come back empty: image engines get 5 s, and other timeouts are tuned.
- Fixed the "Ask AI" label in suggestions.

## 0.8.1

- Search engine icon shows up when you add DuckDuckXNG to your browser (the icon is now embedded in `opensearch.xml`).
- Every result has an icon. When DuckDuckGo has none, it tries the parent domain (www.chess.com gets chess.com's), then Google, then the site's own icon, and finally a coloured letter.

## 0.8

### Layout
- Results page spacing, gutter, search box width, tabs and filter row lined up with the real thing.
- Results show the bare domain, same-site duplicates are dropped, snippets clamp to 3 lines.
- "Searches related to" moved under the results; videos come after the 6th result.
- Header tagline and menu button, a Share Feedback button, outline settings gear.

### Search Assist
- New sparkle icon; the header button morphs to a lone sparkle on hover.
- Thin two-arc border that spins while an answer loads, then holds a second and fades out.
- Card slides open, grows smoothly as the answer streams in, and the footer fades in.
- "Was this helpful?" thumbs under the card.

### Filters
- Private shows a popover; its tick swaps to a shield on hover and open.
- Thinner chevrons that flip when a menu is open; region switch goes grey when off.
- Colours and hover states matched across the header, filters, card and results.

## 0.7.1

- Results show the site's name instead of its domain ("Wise", "Xe", "TradingView").
- Results from the same site are grouped as sitelinks under the first one, in two columns.
- ··· menu on each result: only show this site, hide this site, copy link.
- Currency card footer adds Terms and a "Was this helpful?" thumbs up / down.

## 0.7

### Instant answers
- Currency converter works with just an amount ("3 usd", "500 baht", "£5") and converts to GBP, or to USD when you start in pounds.
- About 50 currencies, symbols like ₹ ₩ ₽ ₺ ₪ ฿ ₫, and names like "ghana cedis", "us dollars", "rupees", "yuan".
- Converter card restyled: two decimal places, outlined dropdowns, and a rate, time and source line under the card.
- Search Assist no longer runs when the calculator or an instant answer (currency, units, weather, definitions) is shown. Turning it on by hand gives the converted amount instead of a written answer.

### Dropdowns
- Custom dropdowns everywhere (converters and settings): search box on long lists, tick on the current choice, fade in and out.
- Menus stay open through small scrolls and close after scrolling further.

### Filters
- New filter row: Private menu (clears saved chats), region on/off switch, Safe search, Any time.
- Filters changed from their defaults show in bold.

### Search Assist
- New icon.
- Header button gets a highlight while Search Assist is showing, with no layout shift.
- Spinning gradient border while an answer loads.
- Card opens out from a thin strip and collapses smoothly when closed.
- Copy, info and settings buttons have tooltips and grow on hover.
- Info button opens an About window.
- Show-frequency pills slide between options and the pill bar animates in.
- Source pill lines up with the text.
- Small model no longer repeats the date or tells you to use a website.

### Fixes
- Header links no longer turn purple once visited.
- Smooth colour fades on buttons, tabs, dropdowns and links.
