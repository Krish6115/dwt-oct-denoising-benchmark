README
Multiscale Sparsity Based Tomographic Denoising (MSBTD)

Main.m: the file to run the software
Instructions how to use the GUI_interface
Step 1: click the 'open test' button to input the test noisy image and click the 'open averaged'button to input the averaged image
Step 2: setting the parameters for MSBTD method. (the default parameters are used in our method, but you can tune it yourse)
Step 3: click the 'MSBTD method'to run MSBTD and click the 'Tikhonov method'to run the Tikhonov for comparison (visually denoised results will be automatically shown in the top left and the PSNR results will also be shown in bottom left)
Step 4: click the 'save' button to save the results as the .tif or .mat format
Step 5: compute the MSR by select a region from the test image (click the buttion 'select a region from the test image')
Step 6: compute the CNR by first select a background region from the test image (click the buttion 'select a background region from the test image') and then select the foreground region from the test image (click the buttion 'select a foreground region from the test image')  

DEVELOPED FOR THE PAPER
"Sparsity Based Denoising of Spectral Domain Optical Coherence Tomography Images",
Leyuan Fang,Shutao Li,Qing Nie,Joseph A. Izatt,Cynthia A. Biomedical Optics Express, Sparsity Based Denoising of Spectral Domain Optical Coherence Tomography Images",
Leyuan Fang,Shutao Li,Qing Nie,Joseph A. Izatt,Cynthia A. Biomedical Optics Express, Vol. 3 Issue 5, pp.927-942 (2012). 
http://www.opticsinfobase.org/boe/abstract.cfm?uri=boe-3-5-927
COPYRIGHT 2012, DUKE UNIVERSITY AND HUNAN UNIVERSITY
Please contact Leyuan Fang who developed the code under the supervision of Prof. Sina Farsiu and Prof. Shutao Li if you have questions about the code and dataset.
leyuan.fang@duke.edu 