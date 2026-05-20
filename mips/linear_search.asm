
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

    # --- Read array elements ---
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
    jal  linear_search

    bltz $v0, not_found

    move $t9, $v0             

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


linear_search:
    li   $t0, 0                 

ls_loop:
    bge  $t0, $a1, ls_fail     
    sll  $t1, $t0, 2
    add  $t2, $a0, $t1
    lw   $t3, 0($t2)            

    beq  $t3, $a2, ls_found   

    addi $t0, $t0, 1
    j    ls_loop

ls_found:
    move $v0, $t0
    jr   $ra

ls_fail:
    li   $v0, -1
    jr   $ra