// loss30pkg_t5_analytic: 5-tap FFE, per-tap CSD shift-add, Q3.8 samples, Q1.10 coefficients.
// Coefficients [290, -939, 1536, -728, 240].
module ffe_pam4 (
    input  logic               clk,
    input  logic               rst_n,
    input  logic signed [11:0] x_in,
    output logic signed [11:0] y_out
);

    logic signed [11:0] x1, x2, x3, x4;
    logic signed [23:0] xe0; assign xe0 = x_in;
    logic signed [23:0] xe1; assign xe1 = x1;
    logic signed [23:0] xe2; assign xe2 = x2;
    logic signed [23:0] xe3; assign xe3 = x3;
    logic signed [23:0] xe4; assign xe4 = x4;
    logic signed [23:0] t0, t1, t2, t3, t4;

    // tap 0: 290
    assign t0 = (xe0 <<< 8) + (xe0 <<< 5) + (xe0 <<< 1);
    // tap 1: -939
    assign t1 = - (xe1 <<< 10) + (xe1 <<< 6) + (xe1 <<< 4) + (xe1 <<< 2) + xe1;
    // tap 2: 1536
    assign t2 = (xe2 <<< 11) - (xe2 <<< 9);
    // tap 3: -728
    assign t3 = - (xe3 <<< 10) + (xe3 <<< 8) + (xe3 <<< 5) + (xe3 <<< 3);
    // tap 4: 240
    assign t4 = (xe4 <<< 8) - (xe4 <<< 4);

    logic signed [23:0] acc;
    assign acc = t0 + t1 + t2 + t3 + t4;

    logic signed [13:0] shifted;
    assign shifted = acc >>> 10;
    logic signed [11:0] y_next;
    always_comb begin
        if (shifted > 14'sd2047)
            y_next = 12'sd2047;
        else if (shifted < -14'sd2048)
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
            y_out <= 12'sd0;
        end else begin
            x1 <= x_in;
            x2 <= x1;
            x3 <= x2;
            x4 <= x3;
            y_out <= y_next;
        end
    end
endmodule
