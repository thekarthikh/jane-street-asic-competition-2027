; I2C START and STOP demonstration. uio_out[0]=SDA, uio_out[1]=SCL.
; Open-drain convention: output-enable 1 drives low; 0 releases to pull-up.
SET R0, 0
OUT_IO R0
SET R1, 0
SETDIR R1
SET R0, 2
OUT_IO R0
SET R1, 1
SETDIR R1
SET R0, 0
OUT_IO R0
SET R1, 3
SETDIR R1
SET R1, 2
SETDIR R1
SET R1, 0
SETDIR R1
HALT
