# tt-catbot-assets

Public images for CAT-BOT (Josephos/tt-CAT-bot). `cat_logo.png` is the win-card logo; the bot links to it through `logo_url` in config.toml.

`fishing/` holds the moving pictures of the fishing window (`/fish`), and `scenes.py`, which draws them (`python scenes.py <outdir> [spot ...]`, needs numpy and Pillow). Each spot has ten: by day (`fish`) and cursed (`fosh`), the cat waiting and one per size of catch (`none`, `small`, `big`, `huge`). Discord keeps the copy it fetched for a link, so a changed picture needs a new file name. Adding a spot's pictures: [FISHING_SPOTS.md](https://github.com/Josephos/tt-CAT-bot/blob/master/docs/FISHING_SPOTS.md) in the bot's repo.

`rooms/` holds the moving pictures of the tuna shop, the clan bank (ten fill levels, from an empty floor to a golden vault), the trivia quizmaster, the Catsino's tables, Grind Nights and tuna gifts, each with a `-winter` twin, and `rooms.py`, which draws them with the fishing window's cat (`python rooms.py <outdir> [name ...]`). The same rule applies: a changed picture needs a new file name. A redrawn one is written as `<name>-2.gif` (`REDRAWN` in the script), and the old file stays for old messages.
