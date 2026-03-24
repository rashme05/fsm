`timescale 1us/1us

module fsm (
    input  logic clk,
    input  logic rst,
    input  logic valid,
    input  logic ready,
    output logic done
);

typedef enum logic [1:0] {
    IDLE,
    BUSY,
    DONE
} state_t;

state_t state, next_state;

always_ff @(posedge clk) begin
    if (rst)
        state <= IDLE;
    else
        state <= next_state;
end

always_comb begin
    next_state = state;
    done = 0;

    case (state)
        IDLE: begin
            if (valid)
                next_state = BUSY;
        end

        BUSY: begin
            if (!valid)
                next_state = IDLE; 
            else if (ready)
                next_state = DONE;
        end

        DONE: begin
            done = 1;
            next_state = IDLE;
        end
    endcase
end

endmodule
