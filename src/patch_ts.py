"""Separate TS contact experiment. Replace (do not double count) terminal capsules."""
from pathlib import Path
import xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]/'hand'
tree=ET.parse(root/'parts/dexhand021_right_simplified_floating_body.xml')
# Bit 2 is only on the box. The pads cannot hit one another or the bench.
for i in [1,2]:
    g=tree.find(f'.//geom[@name="col_r_f_link{i}_4"]')
    g.attrib.update(contype="0",conaffinity="0")
    for j in range(1,8):
        g=tree.find(f'.//body[@name="force{i}_f{j}"]/geom')
        g.attrib.update(name=f"zone{i}_{j}",contype="0",conaffinity="2")
tree.write(root/'parts/pads.xml',encoding='unicode')
xml=(root/'scenes/pinch.xml').read_text().replace('dexhand021_right_simplified_floating_body.xml','pads.xml').replace('name="cube"','name="cube" contype="3"')
(root/'scenes/pads.xml').write_text(xml)
