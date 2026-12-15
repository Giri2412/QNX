#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <math.h>
#include <errno.h>
#include <unistd.h>
#include <pthread.h>
#include <sched.h>
#include <stdatomic.h>
#ifdef __QNXNTO__
#include <sys/neutrino.h>
#include <sys/netmgr.h>
#endif
static atomic_llong heartbeat;
static atomic_int stop, done, trips, healthy, ready;
static int64_t ns(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return (int64_t)t.tv_sec*1000000000+t.tv_nsec;}
static void wait_until(int64_t t){struct timespec x={t/1000000000,t%1000000000};while(clock_nanosleep(CLOCK_MONOTONIC,TIMER_ABSTIME,&x,0)==EINTR){}}
static void trip(void){atomic_store(&healthy,0);atomic_store(&stop,1);}
static void *watchdog(void *unused){(void)unused;struct sched_param p={.sched_priority=sched_get_priority_max(SCHED_FIFO)-1};int rc=pthread_setschedparam(pthread_self(),SCHED_FIFO,&p);fprintf(stderr,"watchdog scheduling: %s\n",rc?"default (FIFO unavailable)":"FIFO");atomic_store(&ready,1);int stale=0;while(!atomic_load(&done)){int64_t age=ns()-atomic_load(&heartbeat);if(age>20000000){trip();if(!stale){atomic_fetch_add(&trips,1);stale=1;}}else stale=0;wait_until(ns()+1000000);}return NULL;}
#ifdef __QNXNTO__
static int chid,coid;static atomic_int ipc_error;
static void *receiver(void *unused){(void)unused;struct _pulse p;for(;;){if(MsgReceivePulse(chid,&p,sizeof p,NULL)<0){if(errno==EINTR)continue;atomic_store(&ipc_error,1);break;}if(p.code==_PULSE_CODE_MINAVAIL+1)break;if(p.code==_PULSE_CODE_MINAVAIL)fprintf(stderr,"QNX safety pulse: %d\n",p.value.sival_int);}return NULL;}
#endif
int main(int argc,char **argv){int cycles=argc>1?atoi(argv[1]):600;if(cycles<1||cycles>100000)return 2;const char *scenario=argc>2?argv[2]:"combined";if(strcmp(scenario,"combined")&&strcmp(scenario,"normal")&&strcmp(scenario,"heat")&&strcmp(scenario,"stall"))return 2;const int64_t period=10000000;double mean=40,var=1;pthread_t wd;
#ifdef __QNXNTO__
pthread_t rx;chid=ChannelCreate(0);if(chid<0)return 1;coid=ConnectAttach(ND_LOCAL_NODE,0,chid,_NTO_SIDE_CHANNEL,0);if(coid<0)return 1;if(pthread_create(&rx,NULL,receiver,NULL))return 1;
#endif
atomic_store(&heartbeat,ns());if(pthread_create(&wd,NULL,watchdog,NULL))return 1;while(!atomic_load(&ready))wait_until(ns()+1000000);int64_t next=ns();int previous=0;
for(int i=0;i<cycles;i++){next+=period;wait_until(next);int64_t start=ns();double sensor=40+sin(i*.13);if((!strcmp(scenario,"combined")||!strcmp(scenario,"heat"))&&i>=100&&i<125)sensor=95;if((!strcmp(scenario,"combined")||!strcmp(scenario,"stall"))&&i==250)wait_until(start+35000000);double z=fabs(sensor-mean)/sqrt(fmax(var,.25));int invalid=!isfinite(sensor)||sensor>80;int anomaly=z>6;int64_t latency=ns()-next;int missed=latency>=period;int fault=invalid||anomaly||missed;atomic_store(&heartbeat,ns());if(fault)trip();else if(atomic_load(&stop)){if(atomic_fetch_add(&healthy,1)>=29){atomic_store(&stop,0);atomic_store(&healthy,0);}}else{double d=sensor-mean;mean+=.02*d;var=.98*var+.02*d*d;}int stopped=atomic_load(&stop);
#ifdef __QNXNTO__
if(previous!=stopped&&MsgSendPulse(coid,-1,_PULSE_CODE_MINAVAIL,stopped)<0)atomic_store(&ipc_error,1);
#endif
printf("{\"cycle\":%d,\"sensor\":%.3f,\"z\":%.3f,\"latency_us\":%.3f,\"jitter_us\":%.3f,\"missed\":%d,\"fault\":%d,\"stopped\":%d,\"transition\":%d,\"watchdog_trips\":%d}\n",i,sensor,z,latency/1000.0,(start-next)/1000.0,missed,fault,stopped,previous!=stopped,atomic_load(&trips));fflush(stdout);previous=stopped;if(missed)next=ns();}
atomic_store(&done,1);pthread_join(wd,NULL);
#ifdef __QNXNTO__
if(MsgSendPulse(coid,-1,_PULSE_CODE_MINAVAIL+1,0)<0){ChannelDestroy(chid);return 1;}pthread_join(rx,NULL);ConnectDetach(coid);ChannelDestroy(chid);if(atomic_load(&ipc_error))return 1;
#endif
return 0;}
