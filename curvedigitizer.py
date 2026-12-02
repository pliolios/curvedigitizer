'''
Copyright (c) 2020-2026 Pantelis Liolios

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
'''

from tkinter import Tk, filedialog, messagebox, simpledialog

import numpy as np

import matplotlib.pyplot as plt
import matplotlib.image as mpimg


def run():
    '''
    Main function of curve digitizer
    '''

    # open the dialog box
    # first hide the root window
    root = Tk()
    root.withdraw()
    # open the dialog
    filein = filedialog.askopenfilename(
        title="Select image to digitize",
        filetypes=(
            ("JPEG files", "*.jpg *.jpeg"),
            ("PNG files", "*.png"),
            ("All files", "*.*"))
        )
    if len(filein) == 0:
        # nothing selected, return
        return
    
    # show the image    
    img = mpimg.imread(filein)
    _, ax = plt.subplots()
    ax.imshow(img)
    ax.axis('off')  # clear x-axis and y-axis

    # get reference length in x direction
    xfactor = get_reference_length(0)

    # get the reference length in y direction
    yfactor = get_reference_length(1)
    
    # digitize curves until stopped by the user
    reply = True
    while reply:

        messagebox.showinfo("Digitize curve",
            "Please digitize the curve. The first point is the origin. "
            "Left click: select point; Right click: undo; "
            "Middle click or Enter: finish"
            )

        # get the curve points
        x = plt.ginput(
            -1,
            timeout=0,
            show_clicks=True
            )
        x = np.asarray(x)
        
        ax.plot(x[:, 0], x[:, 1], 'g', linewidth=1.5)
        plt.draw()

        # convert the curve points from pixels to coordinates
        x[:, 0] = (x[:, 0] - x[0, 0]) * xfactor
        x[:, 1] = (x[:, 1] - x[0, 1]) * yfactor

        # write the data to a file
        # first get the filename
        valid_file = False

        while not valid_file:
            fileout = filedialog.asksaveasfilename(
                title = "Select file to save the data",
                filetypes = [ ("Simple text files (.txt)", "*.txt") ],
                defaultextension = 'txt'
            )
            if len(fileout) == 0:
                # nothing selected, pop up message to retry
                messagebox.showinfo("Filename error", "Please select a filename to save the data.")
            else:
                valid_file = True

        # write the data to file
        np.savetxt(fileout, x, delimiter='\t')

        
        reply = messagebox.askyesno("Finished?",
            "Digitize another curve?"
            )
    
    # clear the figure
    plt.clf()

def get_reference_length(index):
    '''
    Get the reference length in the requested direction

    USAGE: factor = get_reference_length(index)
    index = 0 for x-direction or 1 for y-direction
    '''

    # define a 'direction' string
    direction = 'x' if index == 0 else 'y'
    order = 'left point, then the right' if index == 0 else 'lower point, then the upper'

    # get the reference length
    reply = False
    while not reply:
        messagebox.showinfo("Select reference length",
            f"Use the mouse to select the reference length in {direction} direction. "
            f"Click the {order} point of the reference length."
            )
        coord = plt.ginput(
            2,
            timeout=0,
            show_clicks=True
            )  # capture only two points
        deltaref = coord[1][index] - coord[0][index]
        if deltaref == 0:
            messagebox.showerror("Error", "The two points must be different.")
            continue

        # ask for a valid length
        valid_length = False
        while not valid_length:
            reflength = simpledialog.askfloat("Enter reference length",
                f"Enter the reference length in {direction} direction")
            if isinstance(reflength, float):
                valid_length = True
            else:
                messagebox.showerror("Error", "Please provide a valid length.")
        
        # calculate scale factor
        factor = reflength / deltaref

        reply = messagebox.askyesno("Length confirmation",
            f"You selected {abs(deltaref):4.0f} pixels in {direction} direction "
            f"corresponding to {reflength:4.4f} units. Is this correct?"
            )
    
    return factor

if __name__ == "__main__":
    '''
    Digitize curves from scanned plots.
    '''
    
    # run the main function    
    run()