
.data
    prompt_size:  .asciiz "Enter array size: "
    prompt_elem:  .asciiz "Enter element: "
    prompt_target:.asciiz "Enter target: "
    msg_found:    .asciiz "FOUND:"
    msg_notfound: .asciiz "NOT_FOUND:-1"
    newline:      .asciiz "\n"
    array:        .space 400

.text
.globl main

main:
    li   $v0, 4
    la   $a0, prompt_size
    syscall

    li   $v0, 5
    syscall
    move $s0, $v0              


    la   $s1, array
    li   $t0, 0

read_loop:
    bge  $t0, $s0, read_done

    li   $v0, 4
    la   $a0, prompt_elem
    syscall

    li   $v0, 5
    syscall

    sll  $t1, $t0, 2
    add  $t2, $s1, $t1
    sw   $v0, 0($t2)

    addi $t0, $t0, 1
    j    read_loop

read_done:

    li   $v0, 4
    la   $a0, prompt_target
    syscall

    li   $v0, 5
    syscall
    move $s2, $v0


    move $a0, $s1
    move $a1, $s0
    move $a2, $s2
    jal  binary_search

    move $t9, $v0

    bltz $t9, not_found

    li   $v0, 4
    la   $a0, msg_found
    syscall

    move $a0, $t9
    li   $v0, 1
    syscall

    li   $v0, 4
    la   $a0, newline
    syscall

    j    exit

not_found:
    li   $v0, 4
    la   $a0, msg_notfound
    syscall

    li   $v0, 4
    la   $a0, newline
    syscall

exit:
    li   $v0, 10
    syscall

binary_search:
    li   $t0, 0                
    addi $t1, $a1, -1         

bs_loop:
    bgt  $t0, $t1, bs_fail   

    add  $t2, $t0, $t1
    srl  $t2, $t2, 1            

    sll  $t3, $t2, 2
    add  $t4, $a0, $t3
    lw   $t5, 0($t4)           

    beq  $t5, $a2, bs_found    

    blt  $t5, $a2, go_right   

    # go left: high = mid - 1
    addi $t1, $t2, -1
    j    bs_loop

go_right:
    addi $t0, $t2, 1           
    j    bs_loop

bs_found:
    move $v0, $t2
    jr   $ra

bs_fail:
    li   $v0, -1
    jr   $ra
