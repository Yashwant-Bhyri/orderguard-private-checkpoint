/* Linux x86-64 kernel fence for the offline reader/MCP only. Not a Bridge launcher. */
#define _GNU_SOURCE
#include <errno.h>
#include <linux/audit.h>
#include <linux/filter.h>
#include <linux/seccomp.h>
#include <stddef.h>
#include <stdio.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/syscall.h>
#include <unistd.h>

#define DENY SECCOMP_RET_ERRNO | (EPERM & SECCOMP_RET_DATA)
#define NO_SYSCALL(n) BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, n, 0, 1), BPF_STMT(BPF_RET | BPF_K, DENY)

int main(int argc, char **argv) {
#if !defined(__linux__) || !defined(__x86_64__)
    return 125;
#else
    if (argc < 2 || argv[1][0] != '/') return 125;
    /* A newly launched child receives only our caller's stdin/stdout/stderr
     * pipes (Python launcher closes other descriptors). New network sockets
     * cannot be created. Local unnamed UNIX socketpairs support event loops. */
    struct sock_filter code[] = {
        BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, arch)),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, AUDIT_ARCH_X86_64, 1, 0),
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_KILL_PROCESS),
        BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, nr)),
        BPF_JUMP(BPF_JMP | BPF_JGE | BPF_K, 0x40000000U, 0, 1),
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_KILL_PROCESS),
        NO_SYSCALL(SYS_socket),
        NO_SYSCALL(SYS_connect),
        NO_SYSCALL(SYS_bind),
        NO_SYSCALL(SYS_listen),
        NO_SYSCALL(SYS_accept),
        NO_SYSCALL(SYS_accept4),
        NO_SYSCALL(SYS_io_uring_setup),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, SYS_socketpair, 0, 3),
        BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, args[0])),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, AF_UNIX, 1, 0),
        BPF_STMT(BPF_RET | BPF_K, DENY),
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ALLOW),
    };
    struct sock_fprog filter = {(unsigned short)(sizeof code / sizeof code[0]), code};
    if (prctl(PR_SET_NO_NEW_PRIVS,1,0,0,0) || syscall(SYS_seccomp,SECCOMP_SET_MODE_FILTER,0,&filter)) {
        perror("offline socket filter unavailable");
        return 125;
    }
    execv(argv[1], argv+1);
    perror("offline exec");
    return 125;
#endif
}
