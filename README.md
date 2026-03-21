# Image Blender GUI

A Python-based desktop application for blending two images using various blend modes (such as Soft Light, Multiply, Overlay, etc.). It features a graphical user interface (GUI) built with Tkinter, allowing for real-time previews and batch processing.

## GUI Screenshot

![Screenshot](screenshot.png)



## Features

- **Graphical Interface**: Easy-to-use GUI built with Tkinter.
- **Multiple Blend Modes**: Supports a wide range of modes including Soft Light, Lighten Only, Dodge, Addition, Darken Only, Multiply, Hard Light, Difference, Subtract, Grain Extract, Grain Merge, Divide, Overlay, and Normal.
- **Real-time Preview**: View the background, foreground, and blended result before saving.
- **Adjustable Opacity**: Fine-tune the blending intensity.
- **Output Customization**:
  - Presets for standard sizes (A4, A3, 4:3, etc.).
  - Custom dimensions and DPI settings.
  - Automatic orientation handling (Landscape/Portrait).
- **Batch Mode**: Automatically generate blended images using *all* available blend modes at once.

## Requirements

- Python 3.x
- [Pillow](https://python-pillow.org/) (PIL Fork)
- [NumPy](https://numpy.org/)
- [blend_modes](https://pypi.org/project/blend_modes/)

## Installation

1.  Clone this repository or download the source code.

2.  Install the required Python packages:

    ```bash
    pip install Pillow numpy blend_modes
    ```

    *Note: Tkinter is usually included with Python. On some Linux distributions, you may need to install it separately (e.g., `sudo apt-get install python3-tk`).*

## Usage

1.  Run the application:

    ```bash
    python gui-blend.py
    ```

2.  **Select Images**:
    - Click "Browse" to select your **Background Image**.
    - Click "Browse" to select your **Foreground Image**.

3.  **Adjust Settings**:
    - Select a **Blend Mode** from the dropdown.
    - Use the slider to set the **Opacity**.
    - Choose an **Output Size** or enter custom dimensions.

4.  **Save Result**:
    - Select an **Output Directory**.
    - Click **Blend Images** to process and save the result.
    - Check **Batch mode** if you wish to export the images using all blend modes simultaneously.

## License

MIT License

## Acknowledgments

- Built with the blend_modes library.