# Sources and third-party notices

GripLab is an independent teaching project. It is not an official release by DexRobot, TaShan, Google DeepMind or a hardware vendor.

* The right-hand assembly, MJCF parts, meshes, original documentation and the two reference text files in 
`hand/` derive from [DexRobot/dexrobot_mujoco](https://github.com/DexRobot/dexrobot_mujoco/tree/9ab142309aa2392d6923601064d3de8c58ba5ee3), copyright 2024 DexRobot. The upstream [Apache License 2.0](hand/LICENSE) accompanies these assets. Only the required right-hand subset is used. Changes include a reduced tabletop scene, revised contact masks, virtual sensors, pose alignment and independent controller code. The WebGL replay includes compact versions of these meshes. The optional third-party native sensor extension is fetched from that commit only by the explicit ts command. Its upstream terms apply.
* Three.js r160, copyright 2010–2023 Three.js authors. [MIT license](ui/LICENSE). Included in the offline viewer and project site.
* [文章《基于MuJoCo接触模型的灵巧手触觉仿真》](https://mp.weixin.qq.com/s/usHWI0n82siMNn_tJ0aKtA) 提供复现实验的动机与部分参数。项目没有转载文章正文、插图或动画。
* [MuJoCo reference](https://mujoco.readthedocs.io/en/3.2.3/XMLreference.html#sensor-touch) describes the native touch model. Other dependencies retain their own licenses.

All generated trajectories, diagrams and renders here are numerical experiments. They do not certify physical hardware.
