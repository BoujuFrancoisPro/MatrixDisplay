import time
import socketio
from luma.led_matrix.device import max7219
from luma.core.interface.serial import spi, noop
from luma.core.render import canvas

def drawGrid(device, buffer):

    with canvas(device) as draw:
        for x in range(32):
            for y in range(32):
                draw.point((x,y), fill=buffer[x][y])

if __name__ == "__main__":

    serial = spi(port=0, device=0, gpio=noop())
    device = max7219(serial, width=32, height=32, rotate=0, block_orientation=-90)
    device.contrast(200)
    print("Device initialized")

    buffer = [[False for _ in range(32)] for _ in range(32)]

    sio = socketio.Client()

    @sio.on('init')
    def on_device_init(grid, saveFiles):
        for i in range(32):
            for j in range(32):
                buffer[i][j] = ("white" if grid[i][j]['value'] else "black")

        drawGrid(device, buffer)

    @sio.on('update_cell')
    def on_paint_cell(data):
        x, y = data['x'], data['y']
        value = data['value']

        fill = ("white" if value else "black")
        buffer[x][y] = fill

        drawGrid(device, buffer)

        # Update the display for each cell update

    sio.connect('https://pixels.francoisbouju.fr')

    @sio.on('load_grid')
    def load_save_file(grid):
        print(grid)
        for i in range(32):
            for j in range(32):
                buffer[i][j] = ("white" if grid[i][j]['value'] else "black")
        drawGrid(device, buffer)

    # Keep the script running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Exiting...")
        sio.disconnect()
