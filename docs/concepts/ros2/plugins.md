# Plugins (pluginlib)

!!! info ""
    A **ROS 2** idea. How ROS2neuro uses it, family by family, is in [Plugin families](../plugins.md).

A *plugin* is a class that a node does not know at compile time: the node loads it **at run time**, by name, from a shared library. ROS 2 provides this with the
[`pluginlib`](https://docs.ros.org/en/rolling/Tutorials/Beginner-Client-Libraries/Pluginlib.html) library. ROS2neuro uses it for everything that has more
than one implementation: a *base package* defines an interface and a generic node, and each *plugin package* provides one implementation, compiled into a shared
library that the node loads at startup.

## What is on this page

| Section | What you find |
|---|---|
| [How it works](#how-it-works) | the parameter, the class loader and the object that the node calls |
| [Anatomy of a plugin package](#anatomy-of-a-plugin-package) | the files of a plugin package: `plugins.xml`, the registration macro and the CMake line |
| [Practical notes](#practical-notes) | what to check when a plugin is not found, and when to release it |

## How it works

```mermaid
flowchart LR
    P["parameter with the plugin class name"] --> N["generic node"]
    N -->|"pluginlib ClassLoader"| L["shared library of the plugin"]
    L --> O["object of the plugin class"]
    N -->|"calls the base interface"| O
```

1. The user selects the implementation with a **parameter** holding the pluginlib class name.
2. The generic node asks the `ClassLoader` for that class.
3. The loader finds it through the `plugins.xml` files exported by the installed packages, loads the library
   and creates the object.
4. From then on the node only calls the methods of the base interface.

Adding a backend never requires changing the generic node.

## Anatomy of a plugin package

Every plugin package has the same layout:

```text
ros2neuro_filters_dc/
├── CMakeLists.txt
├── package.xml
├── plugins.xml          # declares the class(es) for pluginlib
├── include/             # public headers
├── src/                 # implementation
└── test/                # gtest, and sometimes a MATLAB comparison script
```

### `plugins.xml`

Declares, for each class, its name, its C++ type and the base class it implements:

```xml
<library path="ros2neuro_filters_dc">
  <class
      name="ros2neuro_filters_dc/DcFloat"
      type="ros2neuro::filters::DcFloat"
      base_class_type="ros2neuro::filters::Filter&lt;float&gt;">
    <description>DC offset removal filter.</description>
  </class>
</library>
```

- `path` is the name of the shared library built by the package.
- `name` is the class name users write in parameters. When `name` is omitted, `type` is used.
- `base_class_type` must match the base class the generic node loads (note the escaped `<` and `>`).

### Registering the class

In the `.cpp` file, at global scope:

```cpp
#include <pluginlib/class_list_macros.hpp>
PLUGINLIB_EXPORT_CLASS(ros2neuro::filters::DcFloat, ros2neuro::filters::Filter<float>)
```

### `CMakeLists.txt`

The library is built as a shared library, and the description file is exported to the base package:

```cmake
pluginlib_export_plugin_description_file(ros2neuro_filters plugins.xml)
```

Each family uses its own base package name in this call ([`ros2neuro_acquisition`](../../packages/acquisition/index.md), [`ros2neuro_decoder`](../../packages/decoder/index.md),
[`ros2neuro_integrator`](../../packages/integrator/index.md), [`ros2neuro_recorder`](../../packages/recorder/index.md), [`ros2neuro_control`](../../packages/control/index.md), [`ros2neuro_manager`](../../packages/manager/index.md), [`ros2neuro_feedback`](../../packages/feedback/index.md)).

## Practical notes

- A plugin that holds a `shared_ptr` to its node must be released before the node exits, otherwise the class
  loader prints a warning. The control, manager and feedback nodes call `release_plugin()` for this.
- If a plugin class is not found, check that its package is installed, that the workspace is sourced
  (`source install/setup.bash`) and that the class name in the parameter matches `plugins.xml` exactly.
- [`ros2neuro_devel_test`](../../reproducibility/packages/index.md) shows complete parameter files that select a plugin for every node.

See the tutorials [Writing a filter plugin](../../tutorials/filter-plugin/index.md) and
[Writing an integrator plugin](../../tutorials/integrator-plugin/index.md) for a complete, compilable example.

---

**Next:** [Parameters and parameter files](parameters.md) · [back to ROS 2 concepts](index.md)
