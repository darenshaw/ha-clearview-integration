# Clearview UI for Home Assistant

On-screen controls for the [Clearview themes](https://github.com/darenshaw/ha-clearview-themes): calm, tinted, readable themes for people with ADHD, autism, dyslexia or visual stress, low vision, or colour blindness.

You don't need to edit any files. Choose a background colour, text size, text weight and contrast with dropdowns and a slider, and the screen updates within a couple of seconds.

![The Clearview background colours](https://raw.githubusercontent.com/darenshaw/ha-clearview-integration/main/images/preview.png)

## How it fits with Clearview Themes

Clearview UI is the on-screen companion to [**Clearview Themes**](https://github.com/darenshaw/ha-clearview-themes).

- **It only works with the Clearview themes.** The controls change the **Clearview Custom** theme and nothing else. If a person or a dashboard is using any other theme, the sliders won't change what they see. To see your changes, pick **Clearview Custom** in your profile (step 5), or set it on a dashboard view.
- **You don't need to install the themes separately.** Clearview UI adds all 20 Clearview themes for you. If `themes/clearview-themes.yaml` doesn't exist, Clearview UI creates it and keeps it up to date. If you put that file there yourself, Clearview UI leaves it alone, so your own changes are safe. To let Clearview UI manage it instead, rename or delete your copy, then reload the integration.
- **Happy editing YAML?** You can use [Clearview Themes](https://github.com/darenshaw/ha-clearview-themes) on its own, without this integration. Its guide explains every setting.

## What you get

- **20 ready-made themes**: ten backgrounds (Cream, Pale Blue, Pale Green, Peach, Lilac, Rose, Aqua, Yellow, Grey and Calm Dark), each in a standard and a **Large** version.
- **Clearview Custom**: one extra theme that you set up yourself with these controls:

| Control | Choices |
|---|---|
| Background colour | any of the ten backgrounds |
| Invert | light text in your chosen colour on a near-black background |
| Text size | 100% to 160% |
| Text weight | Regular, Medium, Bold |
| Contrast | Soft (gentler) or Strong (darker text) |

Every combination is checked so that the main text stays easy to read (WCAG AAA contrast).

## Install

This takes about 5 minutes, in 5 steps.

**Before you start:** installing changes nothing you can see. Your screens stay exactly as they are until **you** pick a Clearview theme in step 5. You can switch back at any time.

You need [HACS](https://hacs.xyz) installed.

### Step 1: Open Clearview UI in HACS

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=darenshaw&repository=ha-clearview-integration&category=integration)

If Home Assistant asks "Add custom repository?", tap **Add**.

### Step 2: Download

Tap **Download** at the bottom right, then tap **Download** again to confirm.

### Step 3: Restart Home Assistant

[![Restart](https://my.home-assistant.io/badges/server_controls.svg)](https://my.home-assistant.io/redirect/server_controls/)

Tap **Restart**, then **Restart Home Assistant**. Wait about a minute until the page comes back.

### Step 4: Add Clearview UI

[![Add Clearview UI](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=clearview_ui)

A short form appears, with colour swatches at the top. Pick a background, text size, weight and contrast. If you're not sure, leave everything as it is. Tap **Submit**.

### Step 5: Choose your theme

[![Open your profile](https://my.home-assistant.io/badges/profile.svg)](https://my.home-assistant.io/redirect/profile/)

Under **Theme**, pick **Clearview Custom**. This is the one the controls change. You can also pick any of the ready-made **Clearview** themes.

## Changing the look later

You have two options:

- **In Settings:** go to Settings → Devices & services → **Clearview UI** and tap **Configure**. You'll see the same form as in step 4.
- **On a dashboard:** add an **Entities** card with these four entities, so you can change the look without leaving your dashboard:

```yaml
type: entities
title: Clearview
entities:
  - select.clearview_background_colour
  - switch.clearview_invert
  - number.clearview_text_size
  - select.clearview_text_weight
  - select.clearview_contrast
```

Changes reach everyone using **Clearview Custom** within a couple of seconds.

## If nothing changes on screen

- Check your profile's **Theme** is set to **Clearview Custom**.
- Check the dashboard view doesn't have its own theme. Open the dashboard, tap the pencil, then the pencil next to the view name. **Theme** should be **Backend-selected** or **Clearview Custom**. A view's own theme always wins over your profile.
- Some custom cards set their own colours, so they ignore every theme.

## How to go back

Open your profile (the button in step 5). Under **Theme**, choose **Use default theme**.

To remove Clearview UI completely, go to Settings → Devices & services → Clearview UI → ⋮ → **Delete**. The ready-made themes are kept, so nobody who uses one loses it.

## If you see "Clearview themes are not being loaded"

Your Home Assistant isn't set up to read the themes folder. Most setups already are. Add these lines to `configuration.yaml`, then restart:

```yaml
frontend:
  themes: !include_dir_merge_named themes
```

## For developers

- The colour logic is in `custom_components/clearview_ui/palette.py`. It's shared with the themes repo, so keep the two copies the same.
- Run the tests with `pip install pytest-homeassistant-custom-component` and then `pytest`.

## Licence

MIT
