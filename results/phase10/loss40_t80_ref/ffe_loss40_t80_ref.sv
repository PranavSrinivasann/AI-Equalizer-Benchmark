// loss40_t80_ref: 80-tap FFE, per-tap CSD shift-add, Q3.8 samples, Q1.10 coefficients.
// Coefficients [-4, 14, -28, 49, -83, 139, -236, 404, -683, 1093, -1536, 1515, -389, -14, 203, -269, 232, -171, 97, -61, 23, -38, 47, -66, 60, -49, 25, -86, 261, -446, 332, -196, 43, 55, -94, 88, -78, 55, -28, 3, 11, -13, 3, 8, -7, -5, 9, 7, -22, 25, -17, 9, -10, 18, -26, 26, -19, 5, 3, 3, -14, 18, -14, 4, 14, -33, 42, -32, 3, 32, -39, 15, 0, -15, 26, -24, 14, -4, -1, 3].
module ffe_pam4 (
    input  logic               clk,
    input  logic               rst_n,
    input  logic signed [11:0] x_in,
    output logic signed [11:0] y_out
);

    logic signed [11:0] x1, x2, x3, x4, x5, x6, x7, x8, x9, x10, x11, x12, x13, x14, x15, x16, x17, x18, x19, x20, x21, x22, x23, x24, x25, x26, x27, x28, x29, x30, x31, x32, x33, x34, x35, x36, x37, x38, x39, x40, x41, x42, x43, x44, x45, x46, x47, x48, x49, x50, x51, x52, x53, x54, x55, x56, x57, x58, x59, x60, x61, x62, x63, x64, x65, x66, x67, x68, x69, x70, x71, x72, x73, x74, x75, x76, x77, x78, x79;
    logic signed [25:0] xe0; assign xe0 = x_in;
    logic signed [25:0] xe1; assign xe1 = x1;
    logic signed [25:0] xe2; assign xe2 = x2;
    logic signed [25:0] xe3; assign xe3 = x3;
    logic signed [25:0] xe4; assign xe4 = x4;
    logic signed [25:0] xe5; assign xe5 = x5;
    logic signed [25:0] xe6; assign xe6 = x6;
    logic signed [25:0] xe7; assign xe7 = x7;
    logic signed [25:0] xe8; assign xe8 = x8;
    logic signed [25:0] xe9; assign xe9 = x9;
    logic signed [25:0] xe10; assign xe10 = x10;
    logic signed [25:0] xe11; assign xe11 = x11;
    logic signed [25:0] xe12; assign xe12 = x12;
    logic signed [25:0] xe13; assign xe13 = x13;
    logic signed [25:0] xe14; assign xe14 = x14;
    logic signed [25:0] xe15; assign xe15 = x15;
    logic signed [25:0] xe16; assign xe16 = x16;
    logic signed [25:0] xe17; assign xe17 = x17;
    logic signed [25:0] xe18; assign xe18 = x18;
    logic signed [25:0] xe19; assign xe19 = x19;
    logic signed [25:0] xe20; assign xe20 = x20;
    logic signed [25:0] xe21; assign xe21 = x21;
    logic signed [25:0] xe22; assign xe22 = x22;
    logic signed [25:0] xe23; assign xe23 = x23;
    logic signed [25:0] xe24; assign xe24 = x24;
    logic signed [25:0] xe25; assign xe25 = x25;
    logic signed [25:0] xe26; assign xe26 = x26;
    logic signed [25:0] xe27; assign xe27 = x27;
    logic signed [25:0] xe28; assign xe28 = x28;
    logic signed [25:0] xe29; assign xe29 = x29;
    logic signed [25:0] xe30; assign xe30 = x30;
    logic signed [25:0] xe31; assign xe31 = x31;
    logic signed [25:0] xe32; assign xe32 = x32;
    logic signed [25:0] xe33; assign xe33 = x33;
    logic signed [25:0] xe34; assign xe34 = x34;
    logic signed [25:0] xe35; assign xe35 = x35;
    logic signed [25:0] xe36; assign xe36 = x36;
    logic signed [25:0] xe37; assign xe37 = x37;
    logic signed [25:0] xe38; assign xe38 = x38;
    logic signed [25:0] xe39; assign xe39 = x39;
    logic signed [25:0] xe40; assign xe40 = x40;
    logic signed [25:0] xe41; assign xe41 = x41;
    logic signed [25:0] xe42; assign xe42 = x42;
    logic signed [25:0] xe43; assign xe43 = x43;
    logic signed [25:0] xe44; assign xe44 = x44;
    logic signed [25:0] xe45; assign xe45 = x45;
    logic signed [25:0] xe46; assign xe46 = x46;
    logic signed [25:0] xe47; assign xe47 = x47;
    logic signed [25:0] xe48; assign xe48 = x48;
    logic signed [25:0] xe49; assign xe49 = x49;
    logic signed [25:0] xe50; assign xe50 = x50;
    logic signed [25:0] xe51; assign xe51 = x51;
    logic signed [25:0] xe52; assign xe52 = x52;
    logic signed [25:0] xe53; assign xe53 = x53;
    logic signed [25:0] xe54; assign xe54 = x54;
    logic signed [25:0] xe55; assign xe55 = x55;
    logic signed [25:0] xe56; assign xe56 = x56;
    logic signed [25:0] xe57; assign xe57 = x57;
    logic signed [25:0] xe58; assign xe58 = x58;
    logic signed [25:0] xe59; assign xe59 = x59;
    logic signed [25:0] xe60; assign xe60 = x60;
    logic signed [25:0] xe61; assign xe61 = x61;
    logic signed [25:0] xe62; assign xe62 = x62;
    logic signed [25:0] xe63; assign xe63 = x63;
    logic signed [25:0] xe64; assign xe64 = x64;
    logic signed [25:0] xe65; assign xe65 = x65;
    logic signed [25:0] xe66; assign xe66 = x66;
    logic signed [25:0] xe67; assign xe67 = x67;
    logic signed [25:0] xe68; assign xe68 = x68;
    logic signed [25:0] xe69; assign xe69 = x69;
    logic signed [25:0] xe70; assign xe70 = x70;
    logic signed [25:0] xe71; assign xe71 = x71;
    logic signed [25:0] xe72; assign xe72 = x72;
    logic signed [25:0] xe73; assign xe73 = x73;
    logic signed [25:0] xe74; assign xe74 = x74;
    logic signed [25:0] xe75; assign xe75 = x75;
    logic signed [25:0] xe76; assign xe76 = x76;
    logic signed [25:0] xe77; assign xe77 = x77;
    logic signed [25:0] xe78; assign xe78 = x78;
    logic signed [25:0] xe79; assign xe79 = x79;
    logic signed [25:0] t0, t1, t2, t3, t4, t5, t6, t7, t8, t9, t10, t11, t12, t13, t14, t15, t16, t17, t18, t19, t20, t21, t22, t23, t24, t25, t26, t27, t28, t29, t30, t31, t32, t33, t34, t35, t36, t37, t38, t39, t40, t41, t42, t43, t44, t45, t46, t47, t48, t49, t50, t51, t52, t53, t54, t55, t56, t57, t58, t59, t60, t61, t62, t63, t64, t65, t66, t67, t68, t69, t70, t71, t72, t73, t74, t75, t76, t77, t78, t79;

    // tap 0: -4
    assign t0 = - (xe0 <<< 2);
    // tap 1: 14
    assign t1 = (xe1 <<< 4) - (xe1 <<< 1);
    // tap 2: -28
    assign t2 = - (xe2 <<< 5) + (xe2 <<< 2);
    // tap 3: 49
    assign t3 = (xe3 <<< 6) - (xe3 <<< 4) + xe3;
    // tap 4: -83
    assign t4 = - (xe4 <<< 6) - (xe4 <<< 4) - (xe4 <<< 2) + xe4;
    // tap 5: 139
    assign t5 = (xe5 <<< 7) + (xe5 <<< 4) - (xe5 <<< 2) - xe5;
    // tap 6: -236
    assign t6 = - (xe6 <<< 8) + (xe6 <<< 4) + (xe6 <<< 2);
    // tap 7: 404
    assign t7 = (xe7 <<< 9) - (xe7 <<< 7) + (xe7 <<< 4) + (xe7 <<< 2);
    // tap 8: -683
    assign t8 = - (xe8 <<< 10) + (xe8 <<< 8) + (xe8 <<< 6) + (xe8 <<< 4) + (xe8 <<< 2) + xe8;
    // tap 9: 1093
    assign t9 = (xe9 <<< 10) + (xe9 <<< 6) + (xe9 <<< 2) + xe9;
    // tap 10: -1536
    assign t10 = - (xe10 <<< 11) + (xe10 <<< 9);
    // tap 11: 1515
    assign t11 = (xe11 <<< 11) - (xe11 <<< 9) - (xe11 <<< 4) - (xe11 <<< 2) - xe11;
    // tap 12: -389
    assign t12 = - (xe12 <<< 9) + (xe12 <<< 7) - (xe12 <<< 2) - xe12;
    // tap 13: -14
    assign t13 = - (xe13 <<< 4) + (xe13 <<< 1);
    // tap 14: 203
    assign t14 = (xe14 <<< 8) - (xe14 <<< 6) + (xe14 <<< 4) - (xe14 <<< 2) - xe14;
    // tap 15: -269
    assign t15 = - (xe15 <<< 8) - (xe15 <<< 4) + (xe15 <<< 2) - xe15;
    // tap 16: 232
    assign t16 = (xe16 <<< 8) - (xe16 <<< 5) + (xe16 <<< 3);
    // tap 17: -171
    assign t17 = - (xe17 <<< 8) + (xe17 <<< 6) + (xe17 <<< 4) + (xe17 <<< 2) + xe17;
    // tap 18: 97
    assign t18 = (xe18 <<< 7) - (xe18 <<< 5) + xe18;
    // tap 19: -61
    assign t19 = - (xe19 <<< 6) + (xe19 <<< 2) - xe19;
    // tap 20: 23
    assign t20 = (xe20 <<< 5) - (xe20 <<< 3) - xe20;
    // tap 21: -38
    assign t21 = - (xe21 <<< 5) - (xe21 <<< 3) + (xe21 <<< 1);
    // tap 22: 47
    assign t22 = (xe22 <<< 6) - (xe22 <<< 4) - xe22;
    // tap 23: -66
    assign t23 = - (xe23 <<< 6) - (xe23 <<< 1);
    // tap 24: 60
    assign t24 = (xe24 <<< 6) - (xe24 <<< 2);
    // tap 25: -49
    assign t25 = - (xe25 <<< 6) + (xe25 <<< 4) - xe25;
    // tap 26: 25
    assign t26 = (xe26 <<< 5) - (xe26 <<< 3) + xe26;
    // tap 27: -86
    assign t27 = - (xe27 <<< 7) + (xe27 <<< 5) + (xe27 <<< 3) + (xe27 <<< 1);
    // tap 28: 261
    assign t28 = (xe28 <<< 8) + (xe28 <<< 2) + xe28;
    // tap 29: -446
    assign t29 = - (xe29 <<< 9) + (xe29 <<< 6) + (xe29 <<< 1);
    // tap 30: 332
    assign t30 = (xe30 <<< 8) + (xe30 <<< 6) + (xe30 <<< 4) - (xe30 <<< 2);
    // tap 31: -196
    assign t31 = - (xe31 <<< 8) + (xe31 <<< 6) - (xe31 <<< 2);
    // tap 32: 43
    assign t32 = (xe32 <<< 6) - (xe32 <<< 4) - (xe32 <<< 2) - xe32;
    // tap 33: 55
    assign t33 = (xe33 <<< 6) - (xe33 <<< 3) - xe33;
    // tap 34: -94
    assign t34 = - (xe34 <<< 7) + (xe34 <<< 5) + (xe34 <<< 1);
    // tap 35: 88
    assign t35 = (xe35 <<< 7) - (xe35 <<< 5) - (xe35 <<< 3);
    // tap 36: -78
    assign t36 = - (xe36 <<< 6) - (xe36 <<< 4) + (xe36 <<< 1);
    // tap 37: 55
    assign t37 = (xe37 <<< 6) - (xe37 <<< 3) - xe37;
    // tap 38: -28
    assign t38 = - (xe38 <<< 5) + (xe38 <<< 2);
    // tap 39: 3
    assign t39 = (xe39 <<< 2) - xe39;
    // tap 40: 11
    assign t40 = (xe40 <<< 4) - (xe40 <<< 2) - xe40;
    // tap 41: -13
    assign t41 = - (xe41 <<< 4) + (xe41 <<< 2) - xe41;
    // tap 42: 3
    assign t42 = (xe42 <<< 2) - xe42;
    // tap 43: 8
    assign t43 = (xe43 <<< 3);
    // tap 44: -7
    assign t44 = - (xe44 <<< 3) + xe44;
    // tap 45: -5
    assign t45 = - (xe45 <<< 2) - xe45;
    // tap 46: 9
    assign t46 = (xe46 <<< 3) + xe46;
    // tap 47: 7
    assign t47 = (xe47 <<< 3) - xe47;
    // tap 48: -22
    assign t48 = - (xe48 <<< 5) + (xe48 <<< 3) + (xe48 <<< 1);
    // tap 49: 25
    assign t49 = (xe49 <<< 5) - (xe49 <<< 3) + xe49;
    // tap 50: -17
    assign t50 = - (xe50 <<< 4) - xe50;
    // tap 51: 9
    assign t51 = (xe51 <<< 3) + xe51;
    // tap 52: -10
    assign t52 = - (xe52 <<< 3) - (xe52 <<< 1);
    // tap 53: 18
    assign t53 = (xe53 <<< 4) + (xe53 <<< 1);
    // tap 54: -26
    assign t54 = - (xe54 <<< 5) + (xe54 <<< 3) - (xe54 <<< 1);
    // tap 55: 26
    assign t55 = (xe55 <<< 5) - (xe55 <<< 3) + (xe55 <<< 1);
    // tap 56: -19
    assign t56 = - (xe56 <<< 4) - (xe56 <<< 2) + xe56;
    // tap 57: 5
    assign t57 = (xe57 <<< 2) + xe57;
    // tap 58: 3
    assign t58 = (xe58 <<< 2) - xe58;
    // tap 59: 3
    assign t59 = (xe59 <<< 2) - xe59;
    // tap 60: -14
    assign t60 = - (xe60 <<< 4) + (xe60 <<< 1);
    // tap 61: 18
    assign t61 = (xe61 <<< 4) + (xe61 <<< 1);
    // tap 62: -14
    assign t62 = - (xe62 <<< 4) + (xe62 <<< 1);
    // tap 63: 4
    assign t63 = (xe63 <<< 2);
    // tap 64: 14
    assign t64 = (xe64 <<< 4) - (xe64 <<< 1);
    // tap 65: -33
    assign t65 = - (xe65 <<< 5) - xe65;
    // tap 66: 42
    assign t66 = (xe66 <<< 5) + (xe66 <<< 3) + (xe66 <<< 1);
    // tap 67: -32
    assign t67 = - (xe67 <<< 5);
    // tap 68: 3
    assign t68 = (xe68 <<< 2) - xe68;
    // tap 69: 32
    assign t69 = (xe69 <<< 5);
    // tap 70: -39
    assign t70 = - (xe70 <<< 5) - (xe70 <<< 3) + xe70;
    // tap 71: 15
    assign t71 = (xe71 <<< 4) - xe71;
    // tap 72: 0
    assign t72 = '0;
    // tap 73: -15
    assign t73 = - (xe73 <<< 4) + xe73;
    // tap 74: 26
    assign t74 = (xe74 <<< 5) - (xe74 <<< 3) + (xe74 <<< 1);
    // tap 75: -24
    assign t75 = - (xe75 <<< 5) + (xe75 <<< 3);
    // tap 76: 14
    assign t76 = (xe76 <<< 4) - (xe76 <<< 1);
    // tap 77: -4
    assign t77 = - (xe77 <<< 2);
    // tap 78: -1
    assign t78 = - xe78;
    // tap 79: 3
    assign t79 = (xe79 <<< 2) - xe79;

    logic signed [25:0] acc;
    assign acc = t0 + t1 + t2 + t3 + t4 + t5 + t6 + t7 + t8 + t9 + t10 + t11 + t12 + t13 + t14 + t15 + t16 + t17 + t18 + t19 + t20 + t21 + t22 + t23 + t24 + t25 + t26 + t27 + t28 + t29 + t30 + t31 + t32 + t33 + t34 + t35 + t36 + t37 + t38 + t39 + t40 + t41 + t42 + t43 + t44 + t45 + t46 + t47 + t48 + t49 + t50 + t51 + t52 + t53 + t54 + t55 + t56 + t57 + t58 + t59 + t60 + t61 + t62 + t63 + t64 + t65 + t66 + t67 + t68 + t69 + t70 + t71 + t72 + t73 + t74 + t75 + t76 + t77 + t78 + t79;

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
            x1 <= 12'sd0;
            x2 <= 12'sd0;
            x3 <= 12'sd0;
            x4 <= 12'sd0;
            x5 <= 12'sd0;
            x6 <= 12'sd0;
            x7 <= 12'sd0;
            x8 <= 12'sd0;
            x9 <= 12'sd0;
            x10 <= 12'sd0;
            x11 <= 12'sd0;
            x12 <= 12'sd0;
            x13 <= 12'sd0;
            x14 <= 12'sd0;
            x15 <= 12'sd0;
            x16 <= 12'sd0;
            x17 <= 12'sd0;
            x18 <= 12'sd0;
            x19 <= 12'sd0;
            x20 <= 12'sd0;
            x21 <= 12'sd0;
            x22 <= 12'sd0;
            x23 <= 12'sd0;
            x24 <= 12'sd0;
            x25 <= 12'sd0;
            x26 <= 12'sd0;
            x27 <= 12'sd0;
            x28 <= 12'sd0;
            x29 <= 12'sd0;
            x30 <= 12'sd0;
            x31 <= 12'sd0;
            x32 <= 12'sd0;
            x33 <= 12'sd0;
            x34 <= 12'sd0;
            x35 <= 12'sd0;
            x36 <= 12'sd0;
            x37 <= 12'sd0;
            x38 <= 12'sd0;
            x39 <= 12'sd0;
            x40 <= 12'sd0;
            x41 <= 12'sd0;
            x42 <= 12'sd0;
            x43 <= 12'sd0;
            x44 <= 12'sd0;
            x45 <= 12'sd0;
            x46 <= 12'sd0;
            x47 <= 12'sd0;
            x48 <= 12'sd0;
            x49 <= 12'sd0;
            x50 <= 12'sd0;
            x51 <= 12'sd0;
            x52 <= 12'sd0;
            x53 <= 12'sd0;
            x54 <= 12'sd0;
            x55 <= 12'sd0;
            x56 <= 12'sd0;
            x57 <= 12'sd0;
            x58 <= 12'sd0;
            x59 <= 12'sd0;
            x60 <= 12'sd0;
            x61 <= 12'sd0;
            x62 <= 12'sd0;
            x63 <= 12'sd0;
            x64 <= 12'sd0;
            x65 <= 12'sd0;
            x66 <= 12'sd0;
            x67 <= 12'sd0;
            x68 <= 12'sd0;
            x69 <= 12'sd0;
            x70 <= 12'sd0;
            x71 <= 12'sd0;
            x72 <= 12'sd0;
            x73 <= 12'sd0;
            x74 <= 12'sd0;
            x75 <= 12'sd0;
            x76 <= 12'sd0;
            x77 <= 12'sd0;
            x78 <= 12'sd0;
            x79 <= 12'sd0;
            y_out <= 12'sd0;
        end else begin
            x1 <= x_in;
            x2 <= x1;
            x3 <= x2;
            x4 <= x3;
            x5 <= x4;
            x6 <= x5;
            x7 <= x6;
            x8 <= x7;
            x9 <= x8;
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
            x47 <= x46;
            x48 <= x47;
            x49 <= x48;
            x50 <= x49;
            x51 <= x50;
            x52 <= x51;
            x53 <= x52;
            x54 <= x53;
            x55 <= x54;
            x56 <= x55;
            x57 <= x56;
            x58 <= x57;
            x59 <= x58;
            x60 <= x59;
            x61 <= x60;
            x62 <= x61;
            x63 <= x62;
            x64 <= x63;
            x65 <= x64;
            x66 <= x65;
            x67 <= x66;
            x68 <= x67;
            x69 <= x68;
            x70 <= x69;
            x71 <= x70;
            x72 <= x71;
            x73 <= x72;
            x74 <= x73;
            x75 <= x74;
            x76 <= x75;
            x77 <= x76;
            x78 <= x77;
            x79 <= x78;
            y_out <= y_next;
        end
    end
endmodule
