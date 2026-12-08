`timescale 1ns/1ps
// Self-checking testbench for alu32_serial_top.
// Expected values come from an independent behavioural model written in this file.
module tb_alu32_serial;
    reg  clk = 0, rst_n = 0, shift_en = 0, sdi = 0;
    wire sdo;
    alu32_serial_top uut (.clk(clk), .rst_n(rst_n), .shift_en(shift_en), .sdi(sdi), .sdo(sdo));

    always #50 clk = ~clk;   // 100 ns period (10 MHz) - generous for a 5 V 0.8 um process

    // ---------------- reference model ----------------
    function [35:0] model(input [31:0] a, input [31:0] b, input [3:0] op);
        reg [31:0] y;
        reg [32:0] s;
        reg        cf, vf;
        reg signed [31:0] sa, sb;
        begin
            sa = a; sb = b; y = 32'b0; cf = 1'b0; vf = 1'b0; s = 33'b0;
            case (op)
                4'd0: begin s = {1'b0,a} + {1'b0,b};        y = s[31:0]; cf = s[32];
                            vf = (a[31] == b[31]) && (y[31] != a[31]); end
                4'd1: begin s = {1'b0,a} + {1'b0,~b} + 33'd1; y = s[31:0]; cf = s[32];
                            vf = (a[31] != b[31]) && (y[31] != a[31]); end
                4'd2: y = a & b;
                4'd3: y = a | b;
                4'd4: y = a ^ b;
                4'd5: y = ~(a | b);
                4'd6: y = a << b[4:0];
                4'd7: y = a >> b[4:0];
                4'd8: y = sa >>> b[4:0];
                4'd9: y = (sa < sb) ? 32'd1 : 32'd0;
                4'd10: y = (a < b) ? 32'd1 : 32'd0;
                4'd11: y = b;
                default: y = 32'b0;
            endcase
            model = {y, (y == 32'b0), y[31], cf, vf};
        end
    endfunction

    // ---------------- serial transaction ----------------
    // Loads one 68-bit frame, collects the previous result from sdo, then does the capture clock.
    task transact(input [31:0] a, input [31:0] b, input [3:0] op, output [35:0] prev);
        reg [67:0] din;
        integer k;
        begin
            din = {a, b, op};
            shift_en = 1;
            for (k = 0; k < 68; k = k + 1) begin
                sdi = din[67-k];
                if (k < 36) prev[35-k] = sdo;
                @(negedge clk);
            end
            shift_en = 0; sdi = 0;
            @(negedge clk);           // capture clock
        end
    endtask

    integer errors = 0, checks = 0;
    reg [35:0] got, exp_prev;
    reg        have_prev = 0;

    task run(input [31:0] a, input [31:0] b, input [3:0] op);
        begin
            transact(a, b, op, got);
            if (have_prev) begin
                checks = checks + 1;
                if (got !== exp_prev) begin
                    errors = errors + 1;
                    if (errors <= 10) $display("FAIL: got=%h exp=%h", got, exp_prev);
                end
            end
            exp_prev = model(a, b, op);
            have_prev = 1;
        end
    endtask

    reg [31:0] corner [0:6];
    integer i, j, o, n;
    reg [31:0] ra, rb;

    initial begin
        corner[0] = 32'h0000_0000; corner[1] = 32'h0000_0001; corner[2] = 32'hFFFF_FFFF;
        corner[3] = 32'h7FFF_FFFF; corner[4] = 32'h8000_0000; corner[5] = 32'h5555_5555;
        corner[6] = 32'hAAAA_AAAA;

        // reset check: asynchronous, sdo (y[31]) must read 0 afterwards
        #20 rst_n = 0; #130 rst_n = 1;
        @(negedge clk);
        if (sdo !== 1'b0) begin errors = errors + 1; $display("FAIL: sdo not 0 after reset"); end

        // directed: all 16 opcodes x all corner pairs
        for (o = 0; o < 16; o = o + 1)
            for (i = 0; i < 7; i = i + 1)
                for (j = 0; j < 7; j = j + 1)
                    run(corner[i], corner[j], o[3:0]);

        // shift-amount sweep for the shifter ops
        for (o = 6; o <= 8; o = o + 1)
            for (n = 0; n < 32; n = n + 1)
                run(32'h8000_0001, n, o[3:0]);

        // random
        for (n = 0; n < 3000; n = n + 1) begin
            ra = $random; rb = $random;
            run(ra, rb, $random);
        end
        run(0, 0, 0);   // flush last result

        // mid-operation reset must clear everything
        run(32'hDEAD_BEEF, 32'h1234_5678, 4'd0);
        #20 rst_n = 0; #130 rst_n = 1; @(negedge clk);
        have_prev = 0;
        transact(0, 0, 4'd11, got);
        // after reset the inputs are 0, so the captured result is ALU(0,0,ADD): y=0, zero flag=1
        if (got !== model(32'b0, 32'b0, 4'd0)) begin errors = errors + 1; $display("FAIL: reset state wrong, got=%h", got); end

        $display("checks=%0d errors=%0d", checks, errors);
        if (errors == 0) $display("PASS: alu32_serial_top"); else $display("FAIL: alu32_serial_top");
        $finish;
    end
endmodule
