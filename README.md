# rivernify

Notifications and a notification centre for [river](https://codeberg.org/river/river)
+ rivermonad, in the family of docklet, locklet, spacelet, waymobar and bgmonad.
One Python file; needs `python-gobject`, GTK 4 and `gtk4-layer-shell`.

![Banners arrive and leave, the centre opens as a pile and spreads into a list, the accent changes on the fly, and everything is cleared](docs/demo.webp)

A notification arrives as a banner in the corner and then stays in the
centre, which shows them as a pile:

| | |
|---|---|
| click the pile | it spreads into a list ("Show less" piles it up again) |
| click a notification | runs its action, if it has one, and it is gone |
| drag it towards the edge of the screen | dismisses it (let go early and it snaps back) |
| right click, or the cross | dismisses it too |
| click outside | closes the centre |

Everything that moves is a spring: banners slide in, the pile spreads, a
dragged card snaps back or flies away.

## With rivermonad

rivernify listens to rivermonad's IPC socket (`$RIVERMONAD_SOCKET`), so it
knows the windows and the focus. Without rivermonad the rest works alike.

- **A click goes to the window** of the notification's application, on
  whatever workspace it is, minimised or not, besides running its action. A
  notification without an action becomes clickable when its application has
  a window. (`focus_window`)
- **Focusing an application's window dismisses its notifications**, once
  the window has kept the focus for a moment. (`on_focus`: `dismiss`,
  `seen` to keep them but stop counting them as new, or `none`)
- **No banner from the application you are looking at**: it goes straight
  to the centre, already seen. (`quiet_focused`)
- **No banners over a full screen window**: they wait in the centre and
  show when it ends. (`fullscreen`: `hold` or `show`)

- **On the output that has the focus**: banners and the centre follow it.
  (`output`: `focused`, the name of an output such as `DP-1`, or `""` for
  the compositor to choose)
- **A card names the workspace** of its application's window.
  (`show_workspace`)
- **The status lists the workspaces with notifications waiting**
  (`"workspaces": {"web": 2}`), for a bar to mark them. In `waymobar.hs`,
  `myWorkspaces` of the example below puts a dot on them.

Critical notifications are never held back nor dismissed for you. A
notification is matched to a window by its `desktop-entry` hint and its
application name against the window's app id, so what a script sends with
`notify-send` belongs to no window.

## Commands

    rivernify              start it (it is the notification daemon, in place of mako or swaync)
    rivernify toggle       open the centre, or close it
    rivernify open | close
    rivernify expand       open it with the pile already spread
    rivernify clear        dismiss every notification
    rivernify dnd [on|off|toggle]   do not disturb: no banners (critical ones still show)
    rivernify status       {"dnd": false, "count": 3, "unseen": 1, "open": false, "wm": true, "workspaces": {"web": 2}}
    rivernify test         a few sample notifications, to try a theme
    rivernify reload | quit

The status is also kept in `$XDG_RUNTIME_DIR/rivernify.status`, so a bar can
read it without starting a process.

## Install

Arch Linux: [rivernify](https://aur.archlinux.org/packages/rivernify) in the
AUR (`packaging/arch/PKGBUILD`). Fedora: `packaging/fedora/rivernify.spec`.
The [dotfiles of rivermonad](https://github.com/prietus/rivermonad/tree/main/examples/dotfiles)
come with it set up, and so do rivermonad's scripts that build the whole
desktop on Fedora and Ubuntu. By hand:

    pacman -S python-gobject python-cairo gtk4 gtk4-layer-shell
    git clone https://github.com/prietus/rivernify ~/rivernify
    ln -s ~/rivernify/rivernify ~/.local/bin/rivernify
    mkdir -p ~/.config/rivernify && cp ~/rivernify/examples/config.json ~/.config/rivernify/

`rivermonad.hs`: start it, and let river-fx blur behind the cards:

    spawnOnce "rivernify"
    ...
    fxLayers = [ ..., (layerEffects "rivernify") { leBlur = 1 } ]

`waymobar.hs`: a click on the clock opens the centre:

    withCalendar myCalendar (spawnOnClick "rivernify toggle" (clock "%a %d %b|%H:%M"))

and a dot on the workspaces where an application has notifications waiting
(the label of the workspaces widget is pure, so the widget is rebuilt with
the names rivernify gives):

    myWorkspaces :: Widget
    myWorkspaces = Widget $ \env -> do
      waiting <- newIORef []
      void $ forkIO $ forever $ do
        st <- rivernifyStatus
        let now = case st >>= lookupKey "workspaces" of
              Just (JObj ws) -> map fst ws
              _ -> []
        old <- readIORef waiting
        when (now /= old) (writeIORef waiting now >> redraw env)
        threadDelay 1000000
      pure $ \out -> do
        names <- readIORef waiting
        draw <- startWidget (workspaces defaultWorkspaces { wsLabel = label names }) env
        draw out
      where
        label names w = escape (wsName w)
          ++ (if wsName w `elem` names && not (wsFocused w) then " ●" else "")

    rivernifyStatus :: IO (Maybe JValue)
    rivernifyStatus = do
      dir <- fromMaybe "/tmp" <$> lookupEnv "XDG_RUNTIME_DIR"
      r <- try (readFile (dir ++ "/rivernify.status") >>= \c -> length c `seq` pure c) :: IO (Either SomeException String)
      pure (either (const Nothing) parse r)

`~/.local/share/dbus-1/services/org.freedesktop.Notifications.service` starts
it when a notification arrives and it is not running:

    [D-BUS Service]
    Name=org.freedesktop.Notifications
    Exec=/home/you/.local/bin/rivernify

## Themes

`~/.config/rivernify/config.json` is read again whenever it changes, so a
theme switcher only has to rewrite it (`theme <accent>` rewrites `"accent"`).
Every key is optional; `examples/config.json` has them all with their
defaults.

| key | |
|---|---|
| `accent` | the colour of the glow, the hovered border, progress bars and buttons |
| `colors` | `background`, `text`, `dim`, `faint`, `hover`, `line`, `critical` |
| `font`, `font_size` | |
| `width`, `radius`, `border`, `opacity` | of a card; less opacity lets more of the blur through |
| `shadow`, `shadow_opacity` | how far the shadow spreads (0 = none) and how dark it is |
| `glow`, `glow_opacity` | the halo in the accent colour: when a notification arrives and under the pointer; always, in the critical colour, on urgent ones |
| `icon_size`, `body_lines` | |
| `position` | `top-right` or `top-left` |
| `margin`, `gap` | to the edges of the screen, and between cards |
| `dim` | how dark the rest of the screen gets under the centre |
| `timeout`, `timeout_low`, `timeout_critical` | seconds a banner stays, by urgency; 0 = until you click it |
| `max_banners`, `history`, `pile` | banners at once, notifications kept, cards showing in the pile |
| `focus_window`, `on_focus`, `quiet_focused`, `fullscreen`, `output`, `show_workspace` | see "With rivermonad" |
| `animation` | how cards come and go: `slide`, `pop`, `drop` or `fade` |
| `speed`, `bounce` | of the springs: 1.0 and 0.22; `bounce` 0 = none |

`~/.config/rivernify/style.css` (GTK CSS) is loaded after the built-in
style and also read again when it changes: see `examples/style.css` for the
classes and the named colours (`@rn_accent`...).

Shadows and glow are not CSS: river blurs behind everything a window
paints, so a `box-shadow` outside a card gets a blurred stain under it.
rivernify paints them on a second surface under the cards (namespace
`rivernify-shadow`), from the numbers in `config.json`.

## What it keeps

The notifications of the centre survive a restart
(`~/.local/state/rivernify/history.json`; their pictures in
`~/.cache/rivernify`). A notification stays open for its application until
you dismiss it, so its action still works from the centre for as long as the
application is running.

## License

BSD 3-Clause, see [LICENSE](LICENSE).
