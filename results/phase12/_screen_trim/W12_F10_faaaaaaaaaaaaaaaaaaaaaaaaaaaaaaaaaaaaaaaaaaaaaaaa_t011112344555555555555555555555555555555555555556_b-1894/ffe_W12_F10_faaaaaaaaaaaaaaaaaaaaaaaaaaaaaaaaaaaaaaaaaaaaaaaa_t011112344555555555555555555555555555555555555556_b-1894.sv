// margin-guided FFE: W=12, F=10, coefficient bits f=[10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10], dropped sample LSBs t=[0, 1, 1, 1, 1, 2, 3, 4, 4, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 6]
// Coefficients (at F) [67, -235, 546, -1071, 1536, -821, 373, -84, -46, 66, -49, 5, 25, -59, 46, -36, 5, 6, -23, 19, -19, 7, -3, -10, 12, -15, 9, -6, -3, 6, -11, 11, -11, 8, -7, 3, -5, 4, -11, 32, -56, 66, -25, -135, 164, -151, 92, -36], accumulator offset -1894.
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
    logic signed [9:0] x5;
    logic signed [8:0] x6;
    logic signed [7:0] x7;
    logic signed [7:0] x8;
    logic signed [6:0] x9;
    logic signed [6:0] x10;
    logic signed [6:0] x11;
    logic signed [6:0] x12;
    logic signed [6:0] x13;
    logic signed [6:0] x14;
    logic signed [6:0] x15;
    logic signed [6:0] x16;
    logic signed [6:0] x17;
    logic signed [6:0] x18;
    logic signed [6:0] x19;
    logic signed [6:0] x20;
    logic signed [6:0] x21;
    logic signed [6:0] x22;
    logic signed [6:0] x23;
    logic signed [6:0] x24;
    logic signed [6:0] x25;
    logic signed [6:0] x26;
    logic signed [6:0] x27;
    logic signed [6:0] x28;
    logic signed [6:0] x29;
    logic signed [6:0] x30;
    logic signed [6:0] x31;
    logic signed [6:0] x32;
    logic signed [6:0] x33;
    logic signed [6:0] x34;
    logic signed [6:0] x35;
    logic signed [6:0] x36;
    logic signed [6:0] x37;
    logic signed [6:0] x38;
    logic signed [6:0] x39;
    logic signed [6:0] x40;
    logic signed [6:0] x41;
    logic signed [6:0] x42;
    logic signed [6:0] x43;
    logic signed [6:0] x44;
    logic signed [6:0] x45;
    logic signed [6:0] x46;
    logic signed [5:0] x47;
    logic signed [24:0] xe0; assign xe0 = x_in;
    logic signed [24:0] xe1; assign xe1 = x1 <<< 1;
    logic signed [24:0] xe2; assign xe2 = x2 <<< 1;
    logic signed [24:0] xe3; assign xe3 = x3 <<< 1;
    logic signed [24:0] xe4; assign xe4 = x4 <<< 1;
    logic signed [24:0] xe5; assign xe5 = x5 <<< 2;
    logic signed [24:0] xe6; assign xe6 = x6 <<< 3;
    logic signed [24:0] xe7; assign xe7 = x7 <<< 4;
    logic signed [24:0] xe8; assign xe8 = x8 <<< 4;
    logic signed [24:0] xe9; assign xe9 = x9 <<< 5;
    logic signed [24:0] xe10; assign xe10 = x10 <<< 5;
    logic signed [24:0] xe11; assign xe11 = x11 <<< 5;
    logic signed [24:0] xe12; assign xe12 = x12 <<< 5;
    logic signed [24:0] xe13; assign xe13 = x13 <<< 5;
    logic signed [24:0] xe14; assign xe14 = x14 <<< 5;
    logic signed [24:0] xe15; assign xe15 = x15 <<< 5;
    logic signed [24:0] xe16; assign xe16 = x16 <<< 5;
    logic signed [24:0] xe17; assign xe17 = x17 <<< 5;
    logic signed [24:0] xe18; assign xe18 = x18 <<< 5;
    logic signed [24:0] xe19; assign xe19 = x19 <<< 5;
    logic signed [24:0] xe20; assign xe20 = x20 <<< 5;
    logic signed [24:0] xe21; assign xe21 = x21 <<< 5;
    logic signed [24:0] xe22; assign xe22 = x22 <<< 5;
    logic signed [24:0] xe23; assign xe23 = x23 <<< 5;
    logic signed [24:0] xe24; assign xe24 = x24 <<< 5;
    logic signed [24:0] xe25; assign xe25 = x25 <<< 5;
    logic signed [24:0] xe26; assign xe26 = x26 <<< 5;
    logic signed [24:0] xe27; assign xe27 = x27 <<< 5;
    logic signed [24:0] xe28; assign xe28 = x28 <<< 5;
    logic signed [24:0] xe29; assign xe29 = x29 <<< 5;
    logic signed [24:0] xe30; assign xe30 = x30 <<< 5;
    logic signed [24:0] xe31; assign xe31 = x31 <<< 5;
    logic signed [24:0] xe32; assign xe32 = x32 <<< 5;
    logic signed [24:0] xe33; assign xe33 = x33 <<< 5;
    logic signed [24:0] xe34; assign xe34 = x34 <<< 5;
    logic signed [24:0] xe35; assign xe35 = x35 <<< 5;
    logic signed [24:0] xe36; assign xe36 = x36 <<< 5;
    logic signed [24:0] xe37; assign xe37 = x37 <<< 5;
    logic signed [24:0] xe38; assign xe38 = x38 <<< 5;
    logic signed [24:0] xe39; assign xe39 = x39 <<< 5;
    logic signed [24:0] xe40; assign xe40 = x40 <<< 5;
    logic signed [24:0] xe41; assign xe41 = x41 <<< 5;
    logic signed [24:0] xe42; assign xe42 = x42 <<< 5;
    logic signed [24:0] xe43; assign xe43 = x43 <<< 5;
    logic signed [24:0] xe44; assign xe44 = x44 <<< 5;
    logic signed [24:0] xe45; assign xe45 = x45 <<< 5;
    logic signed [24:0] xe46; assign xe46 = x46 <<< 5;
    logic signed [24:0] xe47; assign xe47 = x47 <<< 6;
    logic signed [24:0] tt0, tt1, tt2, tt3, tt4, tt5, tt6, tt7, tt8, tt9, tt10, tt11, tt12, tt13, tt14, tt15, tt16, tt17, tt18, tt19, tt20, tt21, tt22, tt23, tt24, tt25, tt26, tt27, tt28, tt29, tt30, tt31, tt32, tt33, tt34, tt35, tt36, tt37, tt38, tt39, tt40, tt41, tt42, tt43, tt44, tt45, tt46, tt47;

    // tap 0: 67 (f=10, drop 0 LSBs)
    assign tt0 = (xe0 <<< 6) + (xe0 <<< 2) - xe0;
    // tap 1: -235 (f=10, drop 1 LSBs)
    assign tt1 = - (xe1 <<< 8) + (xe1 <<< 4) + (xe1 <<< 2) + xe1;
    // tap 2: 546 (f=10, drop 1 LSBs)
    assign tt2 = (xe2 <<< 9) + (xe2 <<< 5) + (xe2 <<< 1);
    // tap 3: -1071 (f=10, drop 1 LSBs)
    assign tt3 = - (xe3 <<< 10) - (xe3 <<< 6) + (xe3 <<< 4) + xe3;
    // tap 4: 1536 (f=10, drop 1 LSBs)
    assign tt4 = (xe4 <<< 11) - (xe4 <<< 9);
    // tap 5: -821 (f=10, drop 2 LSBs)
    assign tt5 = - (xe5 <<< 10) + (xe5 <<< 8) - (xe5 <<< 6) + (xe5 <<< 4) - (xe5 <<< 2) - xe5;
    // tap 6: 373 (f=10, drop 3 LSBs)
    assign tt6 = (xe6 <<< 9) - (xe6 <<< 7) - (xe6 <<< 4) + (xe6 <<< 2) + xe6;
    // tap 7: -84 (f=10, drop 4 LSBs)
    assign tt7 = - (xe7 <<< 6) - (xe7 <<< 4) - (xe7 <<< 2);
    // tap 8: -46 (f=10, drop 4 LSBs)
    assign tt8 = - (xe8 <<< 6) + (xe8 <<< 4) + (xe8 <<< 1);
    // tap 9: 66 (f=10, drop 5 LSBs)
    assign tt9 = (xe9 <<< 6) + (xe9 <<< 1);
    // tap 10: -49 (f=10, drop 5 LSBs)
    assign tt10 = - (xe10 <<< 6) + (xe10 <<< 4) - xe10;
    // tap 11: 5 (f=10, drop 5 LSBs)
    assign tt11 = (xe11 <<< 2) + xe11;
    // tap 12: 25 (f=10, drop 5 LSBs)
    assign tt12 = (xe12 <<< 5) - (xe12 <<< 3) + xe12;
    // tap 13: -59 (f=10, drop 5 LSBs)
    assign tt13 = - (xe13 <<< 6) + (xe13 <<< 2) + xe13;
    // tap 14: 46 (f=10, drop 5 LSBs)
    assign tt14 = (xe14 <<< 6) - (xe14 <<< 4) - (xe14 <<< 1);
    // tap 15: -36 (f=10, drop 5 LSBs)
    assign tt15 = - (xe15 <<< 5) - (xe15 <<< 2);
    // tap 16: 5 (f=10, drop 5 LSBs)
    assign tt16 = (xe16 <<< 2) + xe16;
    // tap 17: 6 (f=10, drop 5 LSBs)
    assign tt17 = (xe17 <<< 3) - (xe17 <<< 1);
    // tap 18: -23 (f=10, drop 5 LSBs)
    assign tt18 = - (xe18 <<< 5) + (xe18 <<< 3) + xe18;
    // tap 19: 19 (f=10, drop 5 LSBs)
    assign tt19 = (xe19 <<< 4) + (xe19 <<< 2) - xe19;
    // tap 20: -19 (f=10, drop 5 LSBs)
    assign tt20 = - (xe20 <<< 4) - (xe20 <<< 2) + xe20;
    // tap 21: 7 (f=10, drop 5 LSBs)
    assign tt21 = (xe21 <<< 3) - xe21;
    // tap 22: -3 (f=10, drop 5 LSBs)
    assign tt22 = - (xe22 <<< 2) + xe22;
    // tap 23: -10 (f=10, drop 5 LSBs)
    assign tt23 = - (xe23 <<< 3) - (xe23 <<< 1);
    // tap 24: 12 (f=10, drop 5 LSBs)
    assign tt24 = (xe24 <<< 4) - (xe24 <<< 2);
    // tap 25: -15 (f=10, drop 5 LSBs)
    assign tt25 = - (xe25 <<< 4) + xe25;
    // tap 26: 9 (f=10, drop 5 LSBs)
    assign tt26 = (xe26 <<< 3) + xe26;
    // tap 27: -6 (f=10, drop 5 LSBs)
    assign tt27 = - (xe27 <<< 3) + (xe27 <<< 1);
    // tap 28: -3 (f=10, drop 5 LSBs)
    assign tt28 = - (xe28 <<< 2) + xe28;
    // tap 29: 6 (f=10, drop 5 LSBs)
    assign tt29 = (xe29 <<< 3) - (xe29 <<< 1);
    // tap 30: -11 (f=10, drop 5 LSBs)
    assign tt30 = - (xe30 <<< 4) + (xe30 <<< 2) + xe30;
    // tap 31: 11 (f=10, drop 5 LSBs)
    assign tt31 = (xe31 <<< 4) - (xe31 <<< 2) - xe31;
    // tap 32: -11 (f=10, drop 5 LSBs)
    assign tt32 = - (xe32 <<< 4) + (xe32 <<< 2) + xe32;
    // tap 33: 8 (f=10, drop 5 LSBs)
    assign tt33 = (xe33 <<< 3);
    // tap 34: -7 (f=10, drop 5 LSBs)
    assign tt34 = - (xe34 <<< 3) + xe34;
    // tap 35: 3 (f=10, drop 5 LSBs)
    assign tt35 = (xe35 <<< 2) - xe35;
    // tap 36: -5 (f=10, drop 5 LSBs)
    assign tt36 = - (xe36 <<< 2) - xe36;
    // tap 37: 4 (f=10, drop 5 LSBs)
    assign tt37 = (xe37 <<< 2);
    // tap 38: -11 (f=10, drop 5 LSBs)
    assign tt38 = - (xe38 <<< 4) + (xe38 <<< 2) + xe38;
    // tap 39: 32 (f=10, drop 5 LSBs)
    assign tt39 = (xe39 <<< 5);
    // tap 40: -56 (f=10, drop 5 LSBs)
    assign tt40 = - (xe40 <<< 6) + (xe40 <<< 3);
    // tap 41: 66 (f=10, drop 5 LSBs)
    assign tt41 = (xe41 <<< 6) + (xe41 <<< 1);
    // tap 42: -25 (f=10, drop 5 LSBs)
    assign tt42 = - (xe42 <<< 5) + (xe42 <<< 3) - xe42;
    // tap 43: -135 (f=10, drop 5 LSBs)
    assign tt43 = - (xe43 <<< 7) - (xe43 <<< 3) + xe43;
    // tap 44: 164 (f=10, drop 5 LSBs)
    assign tt44 = (xe44 <<< 7) + (xe44 <<< 5) + (xe44 <<< 2);
    // tap 45: -151 (f=10, drop 5 LSBs)
    assign tt45 = - (xe45 <<< 7) - (xe45 <<< 5) + (xe45 <<< 3) + xe45;
    // tap 46: 92 (f=10, drop 5 LSBs)
    assign tt46 = (xe46 <<< 7) - (xe46 <<< 5) - (xe46 <<< 2);
    // tap 47: -36 (f=10, drop 6 LSBs)
    assign tt47 = - (xe47 <<< 5) - (xe47 <<< 2);

    logic signed [24:0] acc;
    assign acc = tt0 + tt1 + tt2 + tt3 + tt4 + tt5 + tt6 + tt7 + tt8 + tt9 + tt10 + tt11 + tt12 + tt13 + tt14 + tt15 + tt16 + tt17 + tt18 + tt19 + tt20 + tt21 + tt22 + tt23 + tt24 + tt25 + tt26 + tt27 + tt28 + tt29 + tt30 + tt31 + tt32 + tt33 + tt34 + tt35 + tt36 + tt37 + tt38 + tt39 + tt40 + tt41 + tt42 + tt43 + tt44 + tt45 + tt46 + tt47 - 25'sd1894;

    logic signed [14:0] shifted;
    assign shifted = acc >>> 10;
    logic signed [11:0] y_next;
    always_comb begin
        if (shifted > 15'sd2047)
            y_next = 12'sd2047;
        else if (shifted < -15'sd2048)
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
            x5 <= x4 >>> 1;
            x6 <= x5 >>> 1;
            x7 <= x6 >>> 1;
            x8 <= x7;
            x9 <= x8 >>> 1;
            x10 <= x9;
            x11 <= x10;
            x12 <= x11;
            x13 <= x12;
            x14 <= x13;
            x15 <= x14;
            x16 <= x15;
            x17 <= x16;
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
            x31 <= x30;
            x32 <= x31;
            x33 <= x32;
            x34 <= x33;
            x35 <= x34;
            x36 <= x35;
            x37 <= x36;
            x38 <= x37;
            x39 <= x38;
            x40 <= x39;
            x41 <= x40;
            x42 <= x41;
            x43 <= x42;
            x44 <= x43;
            x45 <= x44;
            x46 <= x45;
            x47 <= x46 >>> 1;
            y_out <= y_next;
        end
    end
endmodule
