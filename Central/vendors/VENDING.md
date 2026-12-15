# HKI 0727 · 鮮飲售賣機

The machine is a fictional Hong Kong refreshment cabinet. It has a hinged front service cover, a glass product case with three independently lit shelves, 27 sample drinks, three moving release items, three selection buttons, a card reader, coin and refund hardware and a separate hinged pickup cover. Each drink has an original shape and physical lettering. There are no imported product images, logos, screen images, operator branding or commercial packaging designs.

## Build on the CI worker

Use a fresh Python process in the vendors directory. This isolates the Blender scene and keeps the module search path separate from the marine builder.

    python3.13 -m pip install bpy==5.2.1 numpy Pillow
    python3.13 check_plan.py
    python3.13 build_vending.py
    python3.13 verify_vending.py
    node validate_glb.cjs Vending_web.glb Beverage_Tea_web.glb Beverage_Soda_web.glb Beverage_Water_web.glb

The Node step is optional and requires the `gltf-validator` package. Required source files include `build_vending.py`, `cabinet.py`, `beverages.py`, `vendor_core.py`, `vendor_points.py`, `verify_vending.py` and `pack_glb.py`. The font is Noto Sans CJK HK Bold under the SIL Open Font License 1.1. Keep `ref/OFL.txt` with `ref/NotoSansCJKhk-Bold.otf`. One font copy in the sibling marine directory also works. You can override the font location with `HKI_CJK_FONT`. Missing fonts fall back to English labels. Blender always converts inscriptions to geometry before export.

The build writes `Vending.blend`, `Vending_web.glb`, `Beverage_Tea_web.glb`, `Beverage_Soda_web.glb`, `Beverage_Water_web.glb`, `vending_points.json` and the measured `Vending.json` report. The standalone GLBs are positioned at the centre of each product base. The build does not use a renderer, download files, operate a network service or change any external project. Run `python vendor_points.py --write` to prepare only the machine interface on the build host. Running the same command without the flag tests clearances in memory.

## Placement and controls

All positions in `vending_points.json` are measured in metres from the machine root, in Blender coordinates at rest. The front points toward −Y, Z is up and the origin is on the floor. The casing is 1.28 m wide and 1.95 m high. Reserve at least 1.31 m of clear width including side vents. Convert source points to Three coordinates by taking (x, z, −y). The glTF graph is already Y up.

The interactive front is a child of `Vend_ServiceDoor`. For mesh-relative controls, add travel to the node's existing rest translation. World-space interaction points are supplied for ray tests and text planes. Each of the two display faces is blank, including an explicit overlay position for live status and price text. The JSON defines the three product codes, fictional HKD prices and pickup route.

| Control | Native custom property | Browser animation |
|---|---|---|
| Vend_ServiceDoor | opening | Rotate local Y from 0° to −88° for service |
| Vend_Flap | opening | Rotate local X from 0° to −102° to lift |
| Vend_Button_Tea, Vend_Button_Soda, Vend_Button_Water | press | Add −0.006 m to local Z at full travel |
| Vend_Refund | press | Add −0.006 m to local Z at full travel |
| Vend_Out_Tea, Vend_Out_Soda, Vend_Out_Water | dispense | Follow the selected product's stored, drop_target, pickup and handoff points |

Animate one item per purchase. Keep the sale item upright while dropping and pushing it onto the tray. When the flap reaches its open angle, move the item toward the player. Reset the cabinet instance after handing off the corresponding standalone product. Keep the display samples on their shelves. All native properties run from 0 to 1. The sale item and all nine samples of each type share an editable mesh. The browser geometry export contains the same independent node transforms at rest. No game logic is baked into these files.
## Pier placement

For Pier 7 the optional `pier7_suggested_mounts` describe two alternatives beside the ticket machines. In the local Marine coordinate system use x = 5.385, y = −21.86, z = 0.088 on the lower concourse or z = 3.55 on the upper deck. Keep the unit at zero yaw relative to Marine. At both levels the proposed cabinet volume, standing area and service-door sweep were checked against triangle bounding boxes of the first marine browser export. Recheck the placement after changes to the pier geometry or adjacent props.
