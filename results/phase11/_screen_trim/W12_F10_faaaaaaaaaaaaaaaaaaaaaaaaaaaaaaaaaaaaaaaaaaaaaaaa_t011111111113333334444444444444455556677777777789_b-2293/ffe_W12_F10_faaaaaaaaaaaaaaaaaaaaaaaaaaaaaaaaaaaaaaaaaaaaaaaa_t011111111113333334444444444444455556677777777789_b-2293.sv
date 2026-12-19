// margin-guided FFE: W=12, F=10, coefficient bits f=[10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10], dropped sample LSBs t=[0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7, 8, 9]
// Coefficients (at F) [7, -21, 44, -80, 139, -238, 406, -684, 1093, -1536, 1516, -389, -13, 201, -268, 232, -173, 99, -61, 23, -36, 46, -66, 62, -50, 25, -84, 257, -441, 325, -191, 39, 58, -98, 94, -84, 59, -30, 5, 7, -6, -6, 14, -7, -13, 26, -18, 5], accumulator offset -2293.
module ffe_pam4 (
    input  logic               clk,
    input  logic               rst_n,
    input  logic signed [11:0] x_in,
    output logic signed [11:0] y_out
);

    logic signed [10:0] x1;
    logic signed [10:0] x2;
    logic signed [10:0] x3;
    logic signed [10:0] x4;
    logic signed [10:0] x5;
    logic signed [10:0] x6;
    logic signed [10:0] x7;
    logic signed [10:0] x8;
    logic signed [10:0] x9;
    logic signed [10:0] x10;
    logic signed [8:0] x11;
    logic signed [8:0] x12;
    logic signed [8:0] x13;
    logic signed [8:0] x14;
    logic signed [8:0] x15;
    logic signed [8:0] x16;
    logic signed [7:0] x17;
    logic signed [7:0] x18;
    logic signed [7:0] x19;
    logic signed [7:0] x20;
    logic signed [7:0] x21;
    logic signed [7:0] x22;
    logic signed [7:0] x23;
    logic signed [7:0] x24;
    logic signed [7:0] x25;
    logic signed [7:0] x26;
    logic signed [7:0] x27;
    logic signed [7:0] x28;
    logic signed [7:0] x29;
    logic signed [7:0] x30;
    logic signed [6:0] x31;
    logic signed [6:0] x32;
    logic signed [6:0] x33;
    logic signed [6:0] x34;
    logic signed [5:0] x35;
    logic signed [5:0] x36;
    logic signed [4:0] x37;
    logic signed [4:0] x38;
    logic signed [4:0] x39;
    logic signed [4:0] x40;
    logic signed [4:0] x41;
    logic signed [4:0] x42;
    logic signed [4:0] x43;
    logic signed [4:0] x44;
    logic signed [4:0] x45;
    logic signed [3:0] x46;
    logic signed [2:0] x47;
    logic signed [25:0] xe0; assign xe0 = x_in;
    logic signed [25:0] xe1; assign xe1 = x1 <<< 1;
    logic signed [25:0] xe2; assign xe2 = x2 <<< 1;
    logic signed [25:0] xe3; assign xe3 = x3 <<< 1;
    logic signed [25:0] xe4; assign xe4 = x4 <<< 1;
    logic signed [25:0] xe5; assign xe5 = x5 <<< 1;
    logic signed [25:0] xe6; assign xe6 = x6 <<< 1;
    logic signed [25:0] xe7; assign xe7 = x7 <<< 1;
    logic signed [25:0] xe8; assign xe8 = x8 <<< 1;
    logic signed [25:0] xe9; assign xe9 = x9 <<< 1;
    logic signed [25:0] xe10; assign xe10 = x10 <<< 1;
    logic signed [25:0] xe11; assign xe11 = x11 <<< 3;
    logic signed [25:0] xe12; assign xe12 = x12 <<< 3;
    logic signed [25:0] xe13; assign xe13 = x13 <<< 3;
    logic signed [25:0] xe14; assign xe14 = x14 <<< 3;
    logic signed [25:0] xe15; assign xe15 = x15 <<< 3;
    logic signed [25:0] xe16; assign xe16 = x16 <<< 3;
    logic signed [25:0] xe17; assign xe17 = x17 <<< 4;
    logic signed [25:0] xe18; assign xe18 = x18 <<< 4;
    logic signed [25:0] xe19; assign xe19 = x19 <<< 4;
    logic signed [25:0] xe20; assign xe20 = x20 <<< 4;
    logic signed [25:0] xe21; assign xe21 = x21 <<< 4;
    logic signed [25:0] xe22; assign xe22 = x22 <<< 4;
    logic signed [25:0] xe23; assign xe23 = x23 <<< 4;
    logic signed [25:0] xe24; assign xe24 = x24 <<< 4;
    logic signed [25:0] xe25; assign xe25 = x25 <<< 4;
    logic signed [25:0] xe26; assign xe26 = x26 <<< 4;
    logic signed [25:0] xe27; assign xe27 = x27 <<< 4;
    logic signed [25:0] xe28; assign xe28 = x28 <<< 4;
    logic signed [25:0] xe29; assign xe29 = x29 <<< 4;
    logic signed [25:0] xe30; assign xe30 = x30 <<< 4;
    logic signed [25:0] xe31; assign xe31 = x31 <<< 5;
    logic signed [25:0] xe32; assign xe32 = x32 <<< 5;
    logic signed [25:0] xe33; assign xe33 = x33 <<< 5;
    logic signed [25:0] xe34; assign xe34 = x34 <<< 5;
    logic signed [25:0] xe35; assign xe35 = x35 <<< 6;
    logic signed [25:0] xe36; assign xe36 = x36 <<< 6;
    logic signed [25:0] xe37; assign xe37 = x37 <<< 7;
    logic signed [25:0] xe38; assign xe38 = x38 <<< 7;
    logic signed [25:0] xe39; assign xe39 = x39 <<< 7;
    logic signed [25:0] xe40; assign xe40 = x40 <<< 7;
    logic signed [25:0] xe41; assign xe41 = x41 <<< 7;
    logic signed [25:0] xe42; assign xe42 = x42 <<< 7;
    logic signed [25:0] xe43; assign xe43 = x43 <<< 7;
    logic signed [25:0] xe44; assign xe44 = x44 <<< 7;
    logic signed [25:0] xe45; assign xe45 = x45 <<< 7;
    logic signed [25:0] xe46; assign xe46 = x46 <<< 8;
    logic signed [25:0] xe47; assign xe47 = x47 <<< 9;
    logic signed [25:0] tt0, tt1, tt2, tt3, tt4, tt5, tt6, tt7, tt8, tt9, tt10, tt11, tt12, tt13, tt14, tt15, tt16, tt17, tt18, tt19, tt20, tt21, tt22, tt23, tt24, tt25, tt26, tt27, tt28, tt29, tt30, tt31, tt32, tt33, tt34, tt35, tt36, tt37, tt38, tt39, tt40, tt41, tt42, tt43, tt44, tt45, tt46, tt47;

    // tap 0: 7 (f=10, drop 0 LSBs)
    assign tt0 = (xe0 <<< 3) - xe0;
    // tap 1: -21 (f=10, drop 1 LSBs)
    assign tt1 = - (xe1 <<< 4) - (xe1 <<< 2) - xe1;
    // tap 2: 44 (f=10, drop 1 LSBs)
    assign tt2 = (xe2 <<< 6) - (xe2 <<< 4) - (xe2 <<< 2);
    // tap 3: -80 (f=10, drop 1 LSBs)
    assign tt3 = - (xe3 <<< 6) - (xe3 <<< 4);
    // tap 4: 139 (f=10, drop 1 LSBs)
    assign tt4 = (xe4 <<< 7) + (xe4 <<< 4) - (xe4 <<< 2) - xe4;
    // tap 5: -238 (f=10, drop 1 LSBs)
    assign tt5 = - (xe5 <<< 8) + (xe5 <<< 4) + (xe5 <<< 1);
    // tap 6: 406 (f=10, drop 1 LSBs)
    assign tt6 = (xe6 <<< 9) - (xe6 <<< 7) + (xe6 <<< 5) - (xe6 <<< 3) - (xe6 <<< 1);
    // tap 7: -684 (f=10, drop 1 LSBs)
    assign tt7 = - (xe7 <<< 10) + (xe7 <<< 8) + (xe7 <<< 6) + (xe7 <<< 4) + (xe7 <<< 2);
    // tap 8: 1093 (f=10, drop 1 LSBs)
    assign tt8 = (xe8 <<< 10) + (xe8 <<< 6) + (xe8 <<< 2) + xe8;
    // tap 9: -1536 (f=10, drop 1 LSBs)
    assign tt9 = - (xe9 <<< 11) + (xe9 <<< 9);
    // tap 10: 1516 (f=10, drop 1 LSBs)
    assign tt10 = (xe10 <<< 11) - (xe10 <<< 9) - (xe10 <<< 4) - (xe10 <<< 2);
    // tap 11: -389 (f=10, drop 3 LSBs)
    assign tt11 = - (xe11 <<< 9) + (xe11 <<< 7) - (xe11 <<< 2) - xe11;
    // tap 12: -13 (f=10, drop 3 LSBs)
    assign tt12 = - (xe12 <<< 4) + (xe12 <<< 2) - xe12;
    // tap 13: 201 (f=10, drop 3 LSBs)
    assign tt13 = (xe13 <<< 8) - (xe13 <<< 6) + (xe13 <<< 3) + xe13;
    // tap 14: -268 (f=10, drop 3 LSBs)
    assign tt14 = - (xe14 <<< 8) - (xe14 <<< 4) + (xe14 <<< 2);
    // tap 15: 232 (f=10, drop 3 LSBs)
    assign tt15 = (xe15 <<< 8) - (xe15 <<< 5) + (xe15 <<< 3);
    // tap 16: -173 (f=10, drop 3 LSBs)
    assign tt16 = - (xe16 <<< 8) + (xe16 <<< 6) + (xe16 <<< 4) + (xe16 <<< 2) - xe16;
    // tap 17: 99 (f=10, drop 4 LSBs)
    assign tt17 = (xe17 <<< 7) - (xe17 <<< 5) + (xe17 <<< 2) - xe17;
    // tap 18: -61 (f=10, drop 4 LSBs)
    assign tt18 = - (xe18 <<< 6) + (xe18 <<< 2) - xe18;
    // tap 19: 23 (f=10, drop 4 LSBs)
    assign tt19 = (xe19 <<< 5) - (xe19 <<< 3) - xe19;
    // tap 20: -36 (f=10, drop 4 LSBs)
    assign tt20 = - (xe20 <<< 5) - (xe20 <<< 2);
    // tap 21: 46 (f=10, drop 4 LSBs)
    assign tt21 = (xe21 <<< 6) - (xe21 <<< 4) - (xe21 <<< 1);
    // tap 22: -66 (f=10, drop 4 LSBs)
    assign tt22 = - (xe22 <<< 6) - (xe22 <<< 1);
    // tap 23: 62 (f=10, drop 4 LSBs)
    assign tt23 = (xe23 <<< 6) - (xe23 <<< 1);
    // tap 24: -50 (f=10, drop 4 LSBs)
    assign tt24 = - (xe24 <<< 6) + (xe24 <<< 4) - (xe24 <<< 1);
    // tap 25: 25 (f=10, drop 4 LSBs)
    assign tt25 = (xe25 <<< 5) - (xe25 <<< 3) + xe25;
    // tap 26: -84 (f=10, drop 4 LSBs)
    assign tt26 = - (xe26 <<< 6) - (xe26 <<< 4) - (xe26 <<< 2);
    // tap 27: 257 (f=10, drop 4 LSBs)
    assign tt27 = (xe27 <<< 8) + xe27;
    // tap 28: -441 (f=10, drop 4 LSBs)
    assign tt28 = - (xe28 <<< 9) + (xe28 <<< 6) + (xe28 <<< 3) - xe28;
    // tap 29: 325 (f=10, drop 4 LSBs)
    assign tt29 = (xe29 <<< 8) + (xe29 <<< 6) + (xe29 <<< 2) + xe29;
    // tap 30: -191 (f=10, drop 4 LSBs)
    assign tt30 = - (xe30 <<< 8) + (xe30 <<< 6) + xe30;
    // tap 31: 39 (f=10, drop 5 LSBs)
    assign tt31 = (xe31 <<< 5) + (xe31 <<< 3) - xe31;
    // tap 32: 58 (f=10, drop 5 LSBs)
    assign tt32 = (xe32 <<< 6) - (xe32 <<< 3) + (xe32 <<< 1);
    // tap 33: -98 (f=10, drop 5 LSBs)
    assign tt33 = - (xe33 <<< 7) + (xe33 <<< 5) - (xe33 <<< 1);
    // tap 34: 94 (f=10, drop 5 LSBs)
    assign tt34 = (xe34 <<< 7) - (xe34 <<< 5) - (xe34 <<< 1);
    // tap 35: -84 (f=10, drop 6 LSBs)
    assign tt35 = - (xe35 <<< 6) - (xe35 <<< 4) - (xe35 <<< 2);
    // tap 36: 59 (f=10, drop 6 LSBs)
    assign tt36 = (xe36 <<< 6) - (xe36 <<< 2) - xe36;
    // tap 37: -30 (f=10, drop 7 LSBs)
    assign tt37 = - (xe37 <<< 5) + (xe37 <<< 1);
    // tap 38: 5 (f=10, drop 7 LSBs)
    assign tt38 = (xe38 <<< 2) + xe38;
    // tap 39: 7 (f=10, drop 7 LSBs)
    assign tt39 = (xe39 <<< 3) - xe39;
    // tap 40: -6 (f=10, drop 7 LSBs)
    assign tt40 = - (xe40 <<< 3) + (xe40 <<< 1);
    // tap 41: -6 (f=10, drop 7 LSBs)
    assign tt41 = - (xe41 <<< 3) + (xe41 <<< 1);
    // tap 42: 14 (f=10, drop 7 LSBs)
    assign tt42 = (xe42 <<< 4) - (xe42 <<< 1);
    // tap 43: -7 (f=10, drop 7 LSBs)
    assign tt43 = - (xe43 <<< 3) + xe43;
    // tap 44: -13 (f=10, drop 7 LSBs)
    assign tt44 = - (xe44 <<< 4) + (xe44 <<< 2) - xe44;
    // tap 45: 26 (f=10, drop 7 LSBs)
    assign tt45 = (xe45 <<< 5) - (xe45 <<< 3) + (xe45 <<< 1);
    // tap 46: -18 (f=10, drop 8 LSBs)
    assign tt46 = - (xe46 <<< 4) - (xe46 <<< 1);
    // tap 47: 5 (f=10, drop 9 LSBs)
    assign tt47 = (xe47 <<< 2) + xe47;

    logic signed [25:0] acc;
    assign acc = tt0 + tt1 + tt2 + tt3 + tt4 + tt5 + tt6 + tt7 + tt8 + tt9 + tt10 + tt11 + tt12 + tt13 + tt14 + tt15 + tt16 + tt17 + tt18 + tt19 + tt20 + tt21 + tt22 + tt23 + tt24 + tt25 + tt26 + tt27 + tt28 + tt29 + tt30 + tt31 + tt32 + tt33 + tt34 + tt35 + tt36 + tt37 + tt38 + tt39 + tt40 + tt41 + tt42 + tt43 + tt44 + tt45 + tt46 + tt47 - 26'sd2293;

    logic signed [15:0] shifted;
    assign shifted = acc >>> 10;
    logic signed [11:0] y_next;
    always_comb begin
        if (shifted > 16'sd2047)
            y_next = 12'sd2047;
        else if (shifted < -16'sd2048)
            y_next = -12'sd2048;
        else
            y_next = shifted[11:0];
    end

    always_ff @(posedge clk) begin
        if (!rst_n) begin
            x1 <= '0;
            x2 <= '0;
            x3 <= '0;
            x4 <= '0;
            x5 <= '0;
            x6 <= '0;
            x7 <= '0;
            x8 <= '0;
            x9 <= '0;
            x10 <= '0;
            x11 <= '0;
            x12 <= '0;
            x13 <= '0;
            x14 <= '0;
            x15 <= '0;
            x16 <= '0;
            x17 <= '0;
            x18 <= '0;
            x19 <= '0;
            x20 <= '0;
            x21 <= '0;
            x22 <= '0;
            x23 <= '0;
            x24 <= '0;
            x25 <= '0;
            x26 <= '0;
            x27 <= '0;
            x28 <= '0;
            x29 <= '0;
            x30 <= '0;
            x31 <= '0;
            x32 <= '0;
            x33 <= '0;
            x34 <= '0;
            x35 <= '0;
            x36 <= '0;
            x37 <= '0;
            x38 <= '0;
            x39 <= '0;
            x40 <= '0;
            x41 <= '0;
            x42 <= '0;
            x43 <= '0;
            x44 <= '0;
            x45 <= '0;
            x46 <= '0;
            x47 <= '0;
            y_out <= '0;
        end else begin
            x1 <= x_in >>> 1;
            x2 <= x1;
            x3 <= x2;
            x4 <= x3;
            x5 <= x4;
            x6 <= x5;
            x7 <= x6;
            x8 <= x7;
            x9 <= x8;
            x10 <= x9;
            x11 <= x10 >>> 2;
            x12 <= x11;
            x13 <= x12;
            x14 <= x13;
            x15 <= x14;
            x16 <= x15;
            x17 <= x16 >>> 1;
            x18 <= x17;
            x19 <= x18;
            x20 <= x19;
            x21 <= x20;
            x22 <= x21;
            x23 <= x22;
            x24 <= x23;
            x25 <= x24;
            x26 <= x25;
            x27 <= x26;
            x28 <= x27;
            x29 <= x28;
            x30 <= x29;
            x31 <= x30 >>> 1;
            x32 <= x31;
            x33 <= x32;
            x34 <= x33;
            x35 <= x34 >>> 1;
            x36 <= x35;
            x37 <= x36 >>> 1;
            x38 <= x37;
            x39 <= x38;
            x40 <= x39;
            x41 <= x40;
            x42 <= x41;
            x43 <= x42;
            x44 <= x43;
            x45 <= x44;
            x46 <= x45 >>> 1;
            x47 <= x46 >>> 1;
            y_out <= y_next;
        end
    end
endmodule
