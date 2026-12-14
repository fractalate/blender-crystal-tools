# Blender Crystal Tools

To install these tools in Blender, add the path to this repository to your Blender scripts directory.

Then, from the python interpreter inside blender, you can import the packages.

Some examples:

```python
import crystaltools.fcc
crystaltools.fcc.make_fcc_unit_cell()
```

![Face Centered Cubic](./fcc_example.png)

```python
import crystaltools.bcc
crystaltools.bcc.make_bcc_unit_cell()
```

![Body Centered Cubic](./bcc_example.png)

This is very much a work-in-progress.
