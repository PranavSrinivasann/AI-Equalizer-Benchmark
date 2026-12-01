// loss40_t5_analytic: 5-tap FFE, per-tap CSD shift-add, Q3.8 samples, Q1.10 coefficients.
// Coefficients [-290, 829, -1453, 1536, -305].
module ffe_pam4 (
    input  logic               clk,
    input  logic               rst_n,
    input  logic signed [11:0] x_in,
    output logic signed [11:0] y_out
);

    logic signed [11:0] x1, x2, x3, x4;
    logic signed [24:0] xe0; assign xe0 = x_in;
    logic signed [24:0] xe1; assign xe1 = x1;
    logic signed [24:0] xe2; assign xe2 = x2;
    logic signed [24:0] xe3; assign xe3 = x3;
    logic signed [24:0] xe4; assign xe4 = x4;
    logic signed [24:0] t0, t1, t2, t3, t4;

    // tap 0: -290
    assign t0 = - (xe0 <<< 8) - (xe0 <<< 5) - (xe0 <<< 1);
    // tap 1: 829
    assign t1 = (xe1 <<< 10) - (xe1 <<< 8) + (xe1 <<< 6) - (xe1 <<< 2) + xe1;
    // tap 2: -1453
    assign t2 = - (xe2 <<< 11) + (xe2 <<< 9) + (xe2 <<< 6) + (xe2 <<< 4) + (xe2 <<< 2) - xe2;
    // tap 3: 1536
    assign t3 = (xe3 <<< 11) - (xe3 <<< 9);
    // tap 4: -305
    assign t4 = - (xe4 <<< 8) - (xe4 <<< 6) + (xe4 <<< 4) - xe4;

    logic signed [24:0] acc;
    assign acc = t0 + t1 + t2 + t3 + t4;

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
