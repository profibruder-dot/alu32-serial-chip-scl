// ===== cla4.v =====
// 4-bit carry-lookahead adder block with group propagate/generate outputs
module cla4 (
    input  wire [3:0] a,
    input  wire [3:0] b,
    input  wire       cin,
    output wire [3:0] sum,
    output wire       cout,
    output wire       gp,   // group propagate
    output wire       gg    // group generate
);
    wire [3:0] p = a ^ b;
    wire [3:0] g = a & b;
    wire [4:0] c;
    assign c[0] = cin;
    assign c[1] = g[0] | (p[0] & c[0]);
    assign c[2] = g[1] | (p[1] & g[0]) | (p[1] & p[0] & c[0]);
    assign c[3] = g[2] | (p[2] & g[1]) | (p[2] & p[1] & g[0])
                | (p[2] & p[1] & p[0] & c[0]);
    assign gg   = g[3] | (p[3] & g[2]) | (p[3] & p[2] & g[1])
                | (p[3] & p[2] & p[1] & g[0]);
    assign gp   = &p;
    assign c[4] = gg | (gp & c[0]);
    assign sum  = p ^ c[3:0];
    assign cout = c[4];
endmodule

// ===== adder32.v =====
// 32-bit adder built from eight 4-bit CLA blocks with group-carry lookahead
module adder32 (
    input  wire [31:0] a,
    input  wire [31:0] b,
    input  wire        cin,
    output wire [31:0] sum,
    output wire        cout
);
    wire [7:0] gp, gg;
    wire [8:0] gc;   // carry into each 4-bit group
    assign gc[0] = cin;
    genvar i;
    generate
        for (i = 0; i < 8; i = i + 1) begin : g_grp
            assign gc[i+1] = gg[i] | (gp[i] & gc[i]);
            cla4 u_cla4 (
                .a   (a[4*i +: 4]),
                .b   (b[4*i +: 4]),
                .cin (gc[i]),
                .sum (sum[4*i +: 4]),
                .cout(),
                .gp  (gp[i]),
                .gg  (gg[i])
            );
        end
    endgenerate
    assign cout = gc[8];
endmodule

// ===== logic_unit.v =====
// Bitwise logic unit
// sel: 00 AND, 01 OR, 10 XOR, 11 NOR
module logic_unit (
    input  wire [31:0] a,
    input  wire [31:0] b,
    input  wire [1:0]  sel,
    output reg  [31:0] y
);
    always @(*) begin
        case (sel)
            2'b00:   y = a & b;
            2'b01:   y = a | b;
            2'b10:   y = a ^ b;
            default: y = ~(a | b);
        endcase
    end
endmodule

// ===== shifter32.v =====
// 32-bit barrel shifter
// mode: 00 SLL, 01 SRL, 10 SRA (11 treated as SRA)
// One right-shifter; left shift = reverse -> shift right -> reverse
module shifter32 (
    input  wire [31:0] a,
    input  wire [4:0]  shamt,
    input  wire [1:0]  mode,
    output wire [31:0] y
);
    wire left = (mode == 2'b00);
    wire fill = mode[1] & a[31];
    function [31:0] rev(input [31:0] x);
        integer k;
        begin
            for (k = 0; k < 32; k = k + 1) rev[k] = x[31-k];
        end
    endfunction
    wire [31:0] s0 = left ? rev(a) : a;
    wire [31:0] s1 = shamt[0] ? {{1{fill}},  s0[31:1]}  : s0;
    wire [31:0] s2 = shamt[1] ? {{2{fill}},  s1[31:2]}  : s1;
    wire [31:0] s3 = shamt[2] ? {{4{fill}},  s2[31:4]}  : s2;
    wire [31:0] s4 = shamt[3] ? {{8{fill}},  s3[31:8]}  : s3;
    wire [31:0] s5 = shamt[4] ? {{16{fill}}, s4[31:16]} : s4;
    assign y = left ? rev(s5) : s5;
endmodule

// ===== alu32.v =====
// 32-bit combinational ALU
//  op    operation
//  0000  ADD        y = a + b
//  0001  SUB        y = a - b
//  0010  AND
//  0011  OR
//  0100  XOR
//  0101  NOR
//  0110  SLL        y = a << b[4:0]
//  0111  SRL        y = a >> b[4:0]
//  1000  SRA        y = a >>> b[4:0]
//  1001  SLT        y = (signed a < signed b)
//  1010  SLTU       y = (a < b unsigned)
//  1011  PASSB      y = b
//  others -> y = 0
// Flags: zero, negative, carry (ADD carry-out / SUB no-borrow), overflow (ADD/SUB only)
module alu32 (
    input  wire [31:0] a,
    input  wire [31:0] b,
    input  wire [3:0]  op,
    output reg  [31:0] y,
    output wire        zero,
    output wire        negative,
    output wire        carry,
    output wire        overflow
);
    localparam OP_ADD = 4'b0000, OP_SUB = 4'b0001, OP_AND = 4'b0010,
               OP_OR  = 4'b0011, OP_XOR = 4'b0100, OP_NOR = 4'b0101,
               OP_SLL = 4'b0110, OP_SRL = 4'b0111, OP_SRA = 4'b1000,
               OP_SLT = 4'b1001, OP_SLTU= 4'b1010, OP_PASSB=4'b1011;
    // adder / subtractor (also used for compares)
    wire do_sub = (op == OP_SUB) | (op == OP_SLT) | (op == OP_SLTU);
    wire addsub = (op == OP_ADD) | (op == OP_SUB);
    wire [31:0] b_x = do_sub ? ~b : b;
    wire [31:0] sum;
    wire        cout;
    adder32 u_add (.a(a), .b(b_x), .cin(do_sub), .sum(sum), .cout(cout));
    wire ovf_raw  = ~(a[31] ^ b_x[31]) & (a[31] ^ sum[31]);
    wire slt_bit  = sum[31] ^ ovf_raw;   // signed a < b
    wire sltu_bit = ~cout;               // borrow
    // logic unit
    wire [31:0] logic_y;
    wire [1:0] lg_sel = (op == OP_AND) ? 2'b00 :
                        (op == OP_OR)  ? 2'b01 :
                        (op == OP_XOR) ? 2'b10 : 2'b11;   // NOR
    logic_unit u_logic (.a(a), .b(b), .sel(lg_sel), .y(logic_y));
    // shifter
    wire [31:0] shift_y;
    wire [1:0] sh_mode = (op == OP_SLL) ? 2'b00 :
                         (op == OP_SRL) ? 2'b01 : 2'b10;
    shifter32 u_shift (.a(a), .shamt(b[4:0]), .mode(sh_mode), .y(shift_y));
    // result mux
    always @(*) begin
        case (op)
            OP_ADD, OP_SUB:          y = sum;
            OP_AND, OP_OR,
            OP_XOR, OP_NOR:          y = logic_y;
            OP_SLL, OP_SRL, OP_SRA:  y = shift_y;
            OP_SLT:                  y = {31'b0, slt_bit};
            OP_SLTU:                 y = {31'b0, sltu_bit};
            OP_PASSB:                y = b;
            default:                 y = 32'b0;
        endcase
    end
    assign zero     = (y == 32'b0);
    assign negative = y[31];
    assign carry    = addsub & cout;
    assign overflow = addsub & ovf_raw;
endmodule

// ===== alu32_serial_top.v =====
// Serial-interface wrapper around alu32 for the SCL 0.8 um (CP8D) shuttle.
// Only 5 signal pins (clk, rst_n, shift_en, sdi, sdo) instead of ~110.
//
// Protocol (all on rising edge of clk, MSB first):
//   shift_en = 1 : 68-bit input frame {a[31:0], b[31:0], op[3:0]} is shifted in on sdi.
//                  At the same time the 36-bit result of the PREVIOUS operation
//                  {y[31:0], zero, negative, carry, overflow} is shifted out on sdo
//                  (bits 0..35 of the frame; later bits of sdo are 0).
//   shift_en = 0 : (1 clock is enough) input register holds, result register captures
//                  the ALU output for the operands currently in the input register.
// Typical use: 68 clocks shift_en=1, 1 clock shift_en=0, repeat. The result of operation N
// appears on sdo during the load of operation N+1.
// rst_n is asynchronous, active low. 104 flip-flops total (68 + 36).
module alu32_serial_top (
    input  wire clk,
    input  wire rst_n,
    input  wire shift_en,
    input  wire sdi,
    output wire sdo
);
    reg [67:0] sr_in;    // {a, b, op}
    reg [35:0] sr_out;   // {y, zero, negative, carry, overflow}

    wire [31:0] y_w;
    wire        z_w, n_w, c_w, v_w;

    alu32 u_alu (
        .a(sr_in[67:36]), .b(sr_in[35:4]), .op(sr_in[3:0]),
        .y(y_w), .zero(z_w), .negative(n_w), .carry(c_w), .overflow(v_w)
    );

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            sr_in  <= 68'b0;
            sr_out <= 36'b0;
        end else if (shift_en) begin
            sr_in  <= {sr_in[66:0], sdi};
            sr_out <= {sr_out[34:0], 1'b0};
        end else begin
            sr_out <= {y_w, z_w, n_w, c_w, v_w};
        end
    end

    assign sdo = sr_out[35];
endmodule

