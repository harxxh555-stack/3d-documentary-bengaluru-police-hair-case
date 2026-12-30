# Medical store website

This makes a simple information website and a counter QR poster for a medical store.
Each shop has its own folder. You change only that folder, run one command, and the site is ready.

The site shows the licence, pharmacist, medicine stock, timings and address, in English and Hindi.
It has no cart, orders, payments or medical advice.

## First time on your computer

1. Install Node.js (version 20 or newer) from https://nodejs.org
2. Open a terminal in this `medical-store` folder.
3. Run `npm install`

## See the sample site

```
npm run build harsh
```

Open `dist/harsh/index.html` in your browser. The poster is `dist/harsh/poster.html`.

## Add a new shop

**1. Copy the folder.** Copy `shops/harsh` and rename the copy, for example `shops/sharma-medical`.
Use small letters, numbers and `-` only.

**2. Fill in `shop.json`.** Open it in any text editor. Keep the `"` marks and commas as they are.

| Setting | What to write |
|---|---|
| `demo` | `true` for a sample site. `false` for the real site. |
| `hospitalPharmacy` | `false` for a normal shop. `true` adds the PTR and PTC price columns. |
| `boardColour` | `green`, `blue` or `maroon`. Choose the one closest to the real shop board. |
| `website` | The full website address, starting with `https://`. The QR code opens this. |
| `name`, `nameHindi` | Shop name, as written on the licence. |
| `tagline`, `taglineHindi` | Small line on the board. Can be empty. |
| `phone`, `whatsapp` | 10 digit numbers. If `whatsapp` is empty, `phone` is used. |
| `licences` | One line for each drug licence. You can add or remove lines. |
| `licenceHolder` | Name of the licence holder. |
| `address`, `landmark` | Full shop address, and a nearby place (can be empty). |
| `mapLink` | In Google Maps, open the shop, press Share, copy the link. If empty, the map searches for the name and address. |
| `pharmacist` | Name and registration number. |
| `timings` | `"08:00-22:00"`, or `"08:00-14:00, 16:00-21:00"` for a lunch break, or `"closed"`, or `"24 hours"`. |
| `stockUpdated` | The date you last checked the stock: year-month-day, such as `"2026-12-30"`. |

If a Hindi setting is empty, the English text is shown in its place.

**3. Add the pharmacist photo.** Put it in the shop folder with the name `pharmacist.jpg`.
The build makes it small and removes hidden location data. Take the pharmacist's permission first.

**4. Fill in `stock.csv`,** as explained below.

**5. Build the site.**

```
npm run build sharma-medical
```

The finished site is in `dist/sharma-medical`.

If something is empty or wrong, you will see `BUILD STOPPED` and a list of what to fix.
With `"demo": false`, the build also stops if any sample details are still there, or if the photo is missing.

## Update the stock every week

1. Open the shop's `stock.csv` in Excel or Google Sheets.
2. Change the rows. In `availability` write `In stock`, `Low stock` or `Out of stock`.
3. Save it as **CSV UTF-8**, with the same file name.
4. In `shop.json`, change `stockUpdated` to today's date. **Do not forget this.** The site shows this date.
5. Run `npm run build sharma-medical`
6. Publish again (see below).

For a hospital pharmacy the first line of `stock.csv` must be:

```
brand,generic,manufacturer,ptr,ptc,availability
```

## Publish for free

Use Cloudflare Pages or Netlify. You need only one. Their buttons can change names over time.

**Cloudflare Pages**

1. Make a free account at https://dash.cloudflare.com and open **Workers & Pages**.
2. Choose **Create application**, then the option to drag and drop your files.
3. Give a project name, such as `sharma-medical`. Your address becomes `https://sharma-medical.pages.dev`
   (if the name is taken, you get a slightly different one).
4. Drop the folder `dist/sharma-medical` and press the deploy button.
5. For the weekly update, open the same project, choose to create a new deployment, and drop the new folder.

**Netlify**

1. Open https://app.netlify.com/drop and drop the folder `dist/sharma-medical`.
2. Make a free account so the site stays online. You can change the site name in its settings.
3. For the weekly update, open the same site, go to **Deploys**, and drop the new folder there.

**After the first time: set the real address**

1. Copy the website address you got into `website` in `shop.json`.
2. Build again and publish again. Now the QR code opens the right website.

## Print the counter poster

1. Open `dist/sharma-medical/poster.html` and press **Print this poster**.
2. Choose paper size **A5**, margins **None**, scale **100%**.
3. Scan the printed code with your phone. It must open the shop's website.

If the website address changes, print a new poster.

## Before you give a real site to a shop

- `demo` is `false`, and the yellow demo bar is gone.
- The licence, holder, pharmacist and address match the licence paper, letter by letter.
- You pressed Call, WhatsApp and Directions on a phone, and all three are correct.
- The shop owner has checked the page against their own copy of the order. This project is not legal advice.
- Do not add an FSDA or government logo, and do not write "FSDA approved".

## For developers

`npm test` checks the build rules. The page design is in `template/`, and the checking code is in `lib/`.
The board letters are Baloo 2 (SIL Open Font License).
