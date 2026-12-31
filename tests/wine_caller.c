/* For the tests, linked into a Windows build run by Wine: takes the call itself and
 * writes its own drop file.  See tests/play.py.  Not part of the door. */
#include <winsock2.h>
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
__attribute__((constructor)) static void conn(void){ const char *p=getenv("T_PORT"),*n=getenv("T_NAME"); WSADATA w; SOCKET s; struct sockaddr_in a={0}; FILE*f; if(!p)return;
 WSAStartup(0x202,&w); s=socket(AF_INET,SOCK_STREAM,0); a.sin_family=AF_INET; a.sin_port=htons((u_short)atoi(p)); a.sin_addr.s_addr=htonl(INADDR_LOOPBACK); if(connect(s,(void*)&a,sizeof a))exit(98);
 f=fopen("door32.sys","w"); fprintf(f,"2\n%d\n38400\nTEST\n1\n%s\n%s\n100\n120\n1\n1\n",(int)s,n,n); fclose(f); putenv("T_PORT="); }
