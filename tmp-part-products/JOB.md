# Create 277 Robux products, one for each part of grade 5 to 10

Justin approved this on 2027-01-01 16:24 UTC, typed in the project chat: "Yes u can create the 277 part lroducts".
He saw the prices first. A product can be taken off sale or repriced, but never deleted, so never create one twice.

- List: `products.jsonl` in this folder, one product a line: `id` (our part), `name`, `price` in Robux, `description`.
- Game: universe 10789223016 (Mecha Protocol). Stop if it is another one.
- Tool: the Studio MCP tool `open_cloud_invoke`, as for the 98 products on 2026-12-22.
  Create: POST /developer-products/v2/universes/10789223016/developer-products with the form fields name, description,
  price, isForSale = true. At most 3 requests a second.
  List: GET /developer-products/v2/universes/10789223016/developer-products/creator?pageSize=50, then pageToken.

Steps
1. Before you open Studio: at most one other Studio window may be open, and C needs 20 GB free. Use a window that is
   already open only if it is this thread's. Nothing in a place is changed, saved or published.
2. List all products that exist. Skip every name from the list that is already there.
3. Create ONE: the first line. Read it back. Name, price and "for sale" must match. If not, stop and report.
4. Create the rest, several calls in parallel where the tool allows it. After an error or timeout, list again before you
   retry, because the product may exist anyway.
5. List everything again. Write `created.json` here: an array of {"productId", "name", "price", "isForSale"} for every
   product whose name starts with "Part: ". Check: 277 rows, 277 different names, every price as in products.jsonl.
6. Commit only `created.json` to this branch (author JustinSu11 <127140341+JustinSu11@users.noreply.github.com>, no
   Claude lines in the message) and push. Close your own Studio window.
7. Report: how many were created, how many existed, anything that failed. Don't touch other products, prices or settings.
   If a permission is missing, try the call first, then report the exact error.
