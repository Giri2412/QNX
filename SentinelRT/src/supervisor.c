#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <poll.h>
#include <signal.h>
#include <sys/wait.h>
#include <time.h>
#include <errno.h>
static long long ms(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return (long long)t.tv_sec*1000+t.tv_nsec/1000000;}
int main(int argc,char **argv){if(argc<3||argc>4){fprintf(stderr,"usage: supervisor worker cycles [kill-after-lines]\n");return 2;}int expected=atoi(argv[2]),inject=argc==4?atoi(argv[3]):-1;if(expected<1)return 2;int fd[2];if(pipe(fd))return 1;pid_t child=fork();if(child<0)return 1;if(!child){close(fd[0]);if(dup2(fd[1],STDOUT_FILENO)<0)_exit(127);close(fd[1]);execl(argv[1],argv[1],argv[2],(char*)0);_exit(127);}close(fd[1]);int count=0,failed=0;long long last=ms();struct pollfd p={fd[0],POLLIN,0};for(;;){int r=poll(&p,1,10);if(r<0){if(errno==EINTR)continue;failed=1;break;}if(r>0){char b[4096];ssize_t n=read(fd[0],b,sizeof b);if(n<=0){if(n<0&&errno==EINTR)continue;break;}for(ssize_t i=0;i<n;i++)if(b[i]=='\n'){count++;last=ms();if(count==inject)kill(child,SIGKILL);}if(fwrite(b,1,n,stdout)!=(size_t)n||fflush(stdout)){failed=1;break;}}if(ms()-last>100){fprintf(stderr,"SUPERVISOR_STOP heartbeat_timeout\n");failed=1;break;}}close(fd[0]);if(failed)kill(child,SIGKILL);int status;pid_t w;do{w=waitpid(child,&status,0);}while(w<0&&errno==EINTR);if(failed||w<0||!WIFEXITED(status)||WEXITSTATUS(status)||count!=expected){fprintf(stderr,"SUPERVISOR_STOP worker_failure samples=%d\n",count);return 3;}return 0;}
