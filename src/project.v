/* LogicLabs programmable protocol engine. SPDX-License-Identifier: Apache-2.0 */
`default_nettype none
module tt_um_logiclabs (
 input wire [7:0] ui_in, output wire [7:0] uo_out, input wire [7:0] uio_in,
 output wire [7:0] uio_out, output wire [7:0] uio_oe, input wire ena,
 input wire clk, input wire rst_n);
 localparam [4:0] OP_NOP=0,OP_SET=1,OP_MOV=2,OP_ADD=3,OP_SUB=4,OP_AND=5,
   OP_OR=6,OP_XOR=7,OP_SHL=8,OP_SHR=9,OP_IN=10,OP_WAIT=11,OP_DELAY=12,
   OP_JMP=13,OP_JZ=14,OP_JNZ=15,OP_LOOP=16,OP_WAIT_EDGE=17,OP_CAPTURE=18,
   OP_HALT=19,OP_OUT=20,OP_OUT_IO=21,OP_SETDIR=22,OP_XCHG=23;
 reg [23:0] mem [0:255]; reg [7:0] r [0:15];
 reg [7:0] pc,timer,timestamp,load_addr,out_reg,io_out_reg,io_oe_reg,edge_last;
 reg running,halted,load_seen; reg [1:0] load_phase; reg [4:0] op;
 reg [3:0] rd,ra,rb; reg [7:0] imm; integer i;
 assign uo_out=out_reg; assign uio_out=io_out_reg; assign uio_oe=io_oe_reg;
 always @(posedge clk or negedge rst_n) begin
   if (!rst_n) begin
     pc<=0; timer<=0; timestamp<=0; load_addr<=0; out_reg<=0; io_out_reg<=0;
     io_oe_reg<=0; edge_last<=0; running<=0; halted<=0; load_seen<=0; load_phase<=0;
     for(i=0;i<16;i=i+1) r[i]<=0;
     for(i=0;i<256;i=i+1) mem[i]<=24'h000000;
   end else begin
     timestamp<=timestamp+1'b1;
     /* ui[0] is a byte strobe; uio_in supplies 3 little-endian bytes/word. */
     if(ui_in[2]) begin running<=0; halted<=1; end
     if(ui_in[3]) begin pc<=0; halted<=0; end
     if(ui_in[0] && !load_seen && !running) begin
       case(load_phase)
         0: mem[load_addr][7:0]<=uio_in;
         1: mem[load_addr][15:8]<=uio_in;
         default: begin mem[load_addr][23:16]<=uio_in; load_addr<=load_addr+1'b1; end
       endcase
       if(load_phase==2) load_phase<=0; else load_phase<=load_phase+1'b1;
     end
     load_seen<=ui_in[0];
     if(ui_in[1] && !halted) running<=1;
     if(running && !halted) begin
       if(timer!=0) timer<=timer-1'b1;
       else begin
         op=mem[pc][23:19]; rd=mem[pc][18:15]; ra=mem[pc][14:11];
         rb=mem[pc][10:8]; imm=mem[pc][7:0]; pc<=pc+1'b1;
         case(op)
           OP_NOP: ; OP_SET: r[rd]<=imm; OP_MOV: r[rd]<=r[ra];
           OP_ADD: r[rd]<=r[ra]+r[rb]; OP_SUB: r[rd]<=r[ra]-r[rb];
           OP_AND: r[rd]<=r[ra]&r[rb]; OP_OR:r[rd]<=r[ra]|r[rb]; OP_XOR:r[rd]<=r[ra]^r[rb];
           OP_SHL:r[rd]<=r[ra]<<imm[2:0]; OP_SHR:r[rd]<=r[ra]>>imm[2:0];
           OP_IN:r[rd]<=imm[0]?uio_in:ui_in;
           OP_WAIT:if((imm[0]?uio_in:ui_in)!=r[ra]) pc<=pc-1'b1;
           OP_DELAY:timer<=imm; OP_JMP:pc<=imm;
           OP_JZ:if(r[rd]==0) pc<=imm; OP_JNZ:if(r[rd]!=0) pc<=imm;
           OP_LOOP:if(r[rd]!=0) begin r[rd]<=r[rd]-1'b1; pc<=imm; end
           OP_WAIT_EDGE:if(uio_in[imm[2:0]]==edge_last[imm[2:0]]) pc<=pc-1'b1;
                        else edge_last[imm[2:0]]<=uio_in[imm[2:0]];
           OP_CAPTURE:r[rd]<=timestamp; OP_HALT:halted<=1; OP_OUT:out_reg<=r[rd];
           OP_OUT_IO:io_out_reg<=r[rd]; OP_SETDIR:io_oe_reg<=r[rd];
           OP_XCHG:begin r[rd]<=r[ra]; r[ra]<=r[rd]; end
           default:halted<=1;
         endcase
       end
     end
   end
 end
 wire _unused=&{ena,1'b0};
endmodule
`default_nettype wire
