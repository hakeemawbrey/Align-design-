# Align beta party venue in Minecraft

1 block = 2 ft. The build is 23 × 57 blocks and is made from the sample layout in the 3D planner.

## Java Edition (made for 26.4)
1. Create World → World type **Superflat**, Game Mode **Creative**, Allow Commands **On**.
2. Before you create it, click **Data Packs**, drag `align_venue_java_datapack.zip` onto the window, and move it to the Selected side.
3. In the world, stand on flat ground and run `/function align:build`. You'll end up in the middle of the studio.
4. Optional: `/function align:party` sets midnight and gives everyone night vision.

## Bedrock (phone, console, Windows) — not tested in game
1. Open `align_venue_bedrock.mcpack` and Minecraft imports it.
2. Create a Flat world with cheats on, and add the pack under Behavior Packs.
3. Stand on flat ground and run `/function align/build`. Then `/function align/party` if you want it at night.

To rebuild after a layout change: `python3 make_minecraft.py ../index.html <out dir> [pasted-layout.json]`
