#!/usr/bin/env python3
# ============================================================
#  proxy_test.py — v2 — test proxies, send working to Telegram
# ============================================================

import asyncio
import time
import json
import re
import httpx
from playwright.async_api import async_playwright

TEST_URL = "https://www.micksgarage.com/basket/jfkwlhc79wazxwyuhxrp3"
TIMEOUT_MS = 30000
TG_BOT_TOKEN = "7327856614:AAG9fY6rjp_wPKTLNnQCgoZdzagla3h9-80"
TG_CHAT_ID = "6843321125"

RAW = """
34.43.46.91:80:kdkayekb:4jfl88kr05ci
34.43.46.91:443:kdkayekb:4jfl88kr05ci
34.43.46.91:443
us-nj.stealthtunnel.net:6060:o0i6f039le1bozi:62B358D4-5ED7-E14C-A931-1D1381A738E6
se-sto.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
se-kis.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
se-sto.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
se-got.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
se-got.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
es-mad.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
ca.stealthtunnel.net:6060:o0i6f039le1bozi:62B358D4-5ED7-E14C-A931-1D1381A738E6
ca-mon.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
us-los.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
jp-tok.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
uk-lon.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
us-nyc.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
de-ber.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
ca-tor.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
ca-tor.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
us-atl.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
in-ban.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
in-ban.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
ca-mon.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
ch-zur.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
es-mad.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
134.209.29.120:3128
23.188.208.26:58049:MamunBoss:Update_Verizon
193.187.88.220:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
155.223.64.100:8080:ebru.devlen:ed.26.ad.
198.199.86.11:3128
51.146.138.10:61234:user_0c04fc78dc44:ROc1Y3Ux
23.188.208.26:58008:MamunBoss:Update_Verizon
45.130.87.3:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
194.33.9.114:64170:nWtrJqsb:RYYEE72Y
45.145.162.63:58536:nWtrJqsb:RYYEE72Y
193.187.88.216:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
194.33.9.136:49520:nWtrJqsb:RYYEE72Y
9.236.133.5:22663:valorbotP818i:iTR3ZMI5Efw6
135.148.117.75:59813:oldg6k2r:oLdG6k2R
46.29.2.168:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
91.240.66.5:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
155.223.64.100:8080:05220000619:47068590166
89.187.170.130:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
200.203.2.192:5432:j9gg8:qjgc1fj4
200.203.3.183:5432:j9gg8:qjgc1fj4
161.35.70.249:80
5.249.177.8:5433:9T1GYK9U3S2B:SAWF8Y0JHSB0
178.92.113.185:5432:nd3xp:rtuwa5ml
178.92.113.59:5432:nd3xp:rtuwa5ml
178.92.112.155:5432:nd3xp:rtuwa5ml
181.177.72.51:8800:213287:jP3gx6hBPhN
181.177.72.27:8800:213287:jP3gx6hBPhN
51.146.137.77:61234:user_cb5c8d152e1c:JLKDFHbf
178.92.113.105:5432:nd3xp:rtuwa5ml
193.187.88.218:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
193.254.17.97:64708:1DnugnypC:4yPtzMd3f
69.33.37.119:62262:tbsjcyzy:DLsg1wxvzwf6
69.33.57.228:51669:ojzuhzfd:UA2peViKA2Oh
200.203.3.30:5432:j9gg8:qjgc1fj4
200.203.1.44:5432:j9gg8:qjgc1fj4
200.203.7.161:5432:j9gg8:qjgc1fj4
200.203.5.139:5432:j9gg8:qjgc1fj4
200.203.5.151:5432:j9gg8:qjgc1fj4
200.203.4.3:5432:j9gg8:qjgc1fj4
200.203.1.11:5432:j9gg8:qjgc1fj4
143.110.179.109:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
198.29.112.46:58369:gwtvzumh:HnJX2CbnTmci
198.29.112.81:53515:dvjcqeka:iP1oVs83z5Zz
200.203.2.95:5432:j9gg8:qjgc1fj4
198.29.112.79:52983:rzimkkmw:2gjCe2j7WBHM
198.29.112.143:58511:ccynhgjb:T3Wiku2QnjLW
198.29.112.139:50883:ecfntjko:eFUuHrkS6HG3
198.29.112.138:63222:fecyblcz:wepP1oVktfiH
193.187.88.222:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
91.240.66.6:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
178.92.112.177:5432:nd3xp:rtuwa5ml
45.130.87.16:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
200.203.6.211:5432:j9gg8:qjgc1fj4
198.29.112.144:60016:sqhxrgsx:4a0JyWZ7ySMY
200.203.6.32:5432:j9gg8:qjgc1fj4
198.29.112.119:57220:rshqgbdm:qaZgHRTd98Il
175.29.133.8:5433:799JRELTBPAE:F7BQ7D3EQSQA
198.29.112.141:65304:hltscjwr:kMMFSFBntLh8
198.29.112.41:60043:fkortznj:2qHT4FbebxVo
200.203.3.172:5432:j9gg8:qjgc1fj4
91.240.67.17:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
89.187.185.78:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
200.203.7.30:5432:j9gg8:qjgc1fj4
198.29.112.82:54656:wnidutnq:FJt81l8jEpCa
198.29.112.54:57741:bhzqiaom:9Qihk1U8ORmn
198.29.107.180:55057:lpckarql:gVZdifmMaQjN
198.29.112.140:62177:lghkbhrn:i3vb4nMESlFr
198.29.112.142:57918:wqdxvhcc:DoYNnJh7MJL3
200.203.1.132:5432:j9gg8:qjgc1fj4
143.110.177.84:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
84.17.63.67:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
198.29.107.190:57724:krkjfkjd:km6K8lbiu3tV
198.29.107.186:56435:euaofhbj:36XOiOjFe8FH
185.152.67.132:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
198.29.107.141:53165:ojqkwiug:pzvnmoWJ8HDE
198.29.107.142:56151:lxihaubi:MWgQqvd6k3FB
202.41.171.9:2086:1101400099291:mooyor4556
202.41.171.9:2086:3700900107896:ratchaburi79
202.41.171.9:2086:1909900310292:idAidA0505
103.170.254.12:49447:fxqi6j3t:fXqI6j3T
181.177.75.209:8800:213287:jP3gx6hBPhN
202.41.171.9:2086:3102002486968:gaogaigar
139.162.78.109:8080
155.223.64.100:8080:esra.karatas:Esra2201
45.130.86.12:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
200.203.2.140:5432:j9gg8:qjgc1fj4
200.203.3.110:5432:j9gg8:qjgc1fj4
200.203.2.201:5432:j9gg8:qjgc1fj4
200.203.6.203:5432:j9gg8:qjgc1fj4
200.203.4.68:5432:j9gg8:qjgc1fj4
82.117.94.14:63126:RrkJjUqfT:jYEH6Emdg
198.29.107.149:51041:eyzbuntg:Z2moaitc7ydC
198.29.107.187:57982:qwahzvve:1xE0aBkKC9Cl
198.29.107.201:56085:shrvscob:JdBSD3mgNIJR
198.29.107.218:58793:yakpoozu:s6Z4wjMRXCZ3
198.29.107.148:53473:cuyjfioa:24w7WM7vaY6e
103.204.108.142:12345:naveed:Qwerty_123ABC
103.183.121.59:34219:y7g4dd8d:Buw96jtGFKA5
198.29.107.195:63035:xogzddfh:6AIlbiwbUBKy
139.59.1.14:8080
198.29.107.145:54050:nqeiwuza:V3wOo9Tk5NH6
185.192.124.108:4443:user:passwrd
198.29.107.175:54133:iqtpbytq:b9jkYzLloM2h
128.199.202.122:8080
198.29.107.183:61829:qplryvju:BTo2H1bPI7Pd
198.29.107.222:49631:nqbxbbuy:wYgis4dyVC2W
181.177.72.155:8800:213287:jP3gx6hBPhN
181.177.75.131:8800:213287:jP3gx6hBPhN
181.177.75.83:8800:213287:jP3gx6hBPhN
138.199.2.53:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
45.130.87.18:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
91.240.67.15:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
102.244.78.61:8086
102.244.78.61:8089
102.244.78.61:8090
195.181.163.139:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
82.102.30.131:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
92.223.73.37:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
196.244.48.124:12345:naveed:Qwerty_123ABC
196.244.48.126:12345:naveed:Qwerty_123ABC
69.33.57.208:53384:hguslkep:VdkJUZpgo6Dr
102.129.151.204:1103:user205740:8f39bh
198.29.112.125:51474:pcxdfjyq:TW9dKzOHKEOG
198.29.112.120:65410:cftckinz:FRx3nO8BqMhT
9.236.133.23:45765:valorbotP818i:iTR3ZMI5Efw6
179.61.252.128:21300:bryanmopo45082:LybCY3F32
3.133.104.151:443:sinamtg:11223344
188.221.9.22:1337:0RHWDqLlr3ju:ip5OzdDP3qBX
51.241.126.32:1337:r6Xb9yQecDJF:nWLDOpuvwC30
102.244.78.61:8083
102.244.78.61:8081
102.244.78.61:8080
102.244.78.61:8088
102.244.78.61:8087
102.244.78.61:8084
102.244.78.61:8084:kdkayekb:4jfl88kr05ci
102.244.78.61:8082
181.177.72.113:8800:213287:jP3gx6hBPhN
181.177.72.65:8800:213287:jP3gx6hBPhN
181.177.75.228:8800:213287:jP3gx6hBPhN
181.177.75.29:8800:213287:jP3gx6hBPhN
91.240.65.6:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
185.232.23.118:10780:purevpn0s14800934:nyT8%21g.cUly6
4.144.146.21:80
ca1.cactussstp.com:3129:bvmbsmie:shibby2511
uk-free-proxy.g-w.info:59782:meetthejack:8ohlsid7hlPenEdsAbQ
de-free-proxy.g-w.info:59784:smoothysuck:ublIUnbiybkvDfgg
ca1.cactussstp.com:3129:hughmuir2:lisamarie11
ca1.cactussstp.com:81:uncpjndo:w77Ebc0h2A
ca1.cactussstp.com:3129:uncpjndo:w77Ebc0h2A
pg.stealthtunnel.net:6060:o0i6f039le1bozi:62B358D4-5ED7-E14C-A931-1D1381A738E6
is-rey.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
us3.cactussstp.com:8080:hughmuir2:lisamarie11
us3.cactussstp.com:81:hughmuir2:lisamarie11
ca1.cactussstp.com:8080:uncpjndo:w77Ebc0h2A
ca1.cactussstp.com:81:bvmbsmie:shibby2511
ca-free-proxy.g-w.info:59785:diehard33:3liubjnixc8456789i
us3.cactussstp.com:81:bvmbsmie:shibby2511
au1.cactussstp.com:8080:uncpjndo:w77Ebc0h2A
us3.cactussstp.com:8080:bvmbsmie:shibby2511
us3.cactussstp.com:3129:uncpjndo:w77Ebc0h2A
us3.cactussstp.com:3129:bvmbsmie:shibby2511
102.244.78.61:8085
au1.cactussstp.com:8080:hughmuir2:lisamarie11
au1.cactussstp.com:3129:bvmbsmie:shibby2511
au1.cactussstp.com:3129:hughmuir2:lisamarie11
pl1.cactussstp.com:81:uxhyvisz:3LF6iyxs19
us3.cactussstp.com:81:uncpjndo:w77Ebc0h2A
us3.cactussstp.com:8080:uncpjndo:w77Ebc0h2A
ch1.cactussstp.com:3129:bvmbsmie:shibby2511
ch1.cactussstp.com:3129:uncpjndo:w77Ebc0h2A
ch1.cactussstp.com:3129:hughmuir2:lisamarie11
ca1.cactussstp.com:81:uxhyvisz:3LF6iyxs19
ca1.cactussstp.com:8080:bvmbsmie:shibby2511
ca1.cactussstp.com:81:hughmuir2:lisamarie11
gateway-002.ro-proxy.com:10009:PXkTVXQW:qvCBNZG8
gateway-001.ro-proxy.com:10009:b2i2YX54:KY3qWoce
ca2.cactussstp.com:81:uxhyvisz:3LF6iyxs19
dbproxy.fszek.hu:3128:0210011612042:0523
ch1.cactussstp.com:3129:yefprelf:dr2gsmab
md1.cactussstp.com:81:uxhyvisz:3LF6iyxs19
ca1.cactussstp.com:8080:hughmuir2:lisamarie11
us3.cactussstp.com:3129:hughmuir2:lisamarie11
au1.cactussstp.com:3129:uncpjndo:w77Ebc0h2A
is-rey.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
us3.cactussstp.com:81:uxhyvisz:3LF6iyxs19
au1.cactussstp.com:81:hughmuir2:lisamarie11
au1.cactussstp.com:81:uncpjndo:w77Ebc0h2A
ch-zur.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
us-buf.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
native.cometvpn.com:12323:01M4RJRZZRCP6WSVE53J8Y9VBA:8uYcfn0dOorwrrCw_session-Xivqotwo_lifetime-24h_skipispstatic-1
s3.airproxy.io:40502:alphalead:xym7SLXRhS3LBG
185.232.23.114:10780:purevpn0s14800934:nyT8%21g.cUly6
uk3.cactussstp.com:3129:bvmbsmie:shibby2511
uk2.cactussstp.com:81:bvmbsmie:shibby2511
uk3.cactussstp.com:3129:uncpjndo:w77Ebc0h2A
uk3.cactussstp.com:3129:hughmuir2:lisamarie11
uk3.cactussstp.com:81:uxhyvisz:3LF6iyxs19
uk2.cactussstp.com:3129:uncpjndo:w77Ebc0h2A
uk2.cactussstp.com:8080:hughmuir2:lisamarie11
uk3.cactussstp.com:81:bvmbsmie:shibby2511
uk2.cactussstp.com:3129:hughmuir2:lisamarie11
uk2.cactussstp.com:81:uxhyvisz:3LF6iyxs19
uk2.cactussstp.com:3129:bvmbsmie:shibby2511
uk3.cactussstp.com:8080:uncpjndo:w77Ebc0h2A
uk3.cactussstp.com:81:uncpjndo:w77Ebc0h2A
uk3.cactussstp.com:8080:bvmbsmie:shibby2511
uk2.cactussstp.com:81:hughmuir2:lisamarie11
uk3.cactussstp.com:81:hughmuir2:lisamarie11
nl1.cactussstp.com:81:uxhyvisz:3LF6iyxs19
bul2.stealthtunnel.net:6060:o0i6f039le1bozi:62B358D4-5ED7-E14C-A931-1D1381A738E6
uk2.cactussstp.com:81:uncpjndo:w77Ebc0h2A
uk2.cactussstp.com:8080:uncpjndo:w77Ebc0h2A
uk3.cactussstp.com:8080:hughmuir2:lisamarie11
uk2.cactussstp.com:8080:bvmbsmie:shibby2511
uk4.cactussstp.com:81:uxhyvisz:3LF6iyxs19
uk1.cactussstp.com:81:uxhyvisz:3LF6iyxs19
us9.cactussstp.com:8080:bvmbsmie:shibby2511
us9.cactussstp.com:8080:hughmuir2:lisamarie11
us-free-proxy.g-w.info:59781:user3proxyserver:huccuAn_oc7o87hubhjYY
us-mia.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
us-mia.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
us-den.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
us-pho.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
us-las.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
us-den.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
lv1.cactussstp.com:81:uncpjndo:w77Ebc0h2A
de-ber.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
us2.cactussstp.com:3129:uncpjndo:w77Ebc0h2A
sk-bra.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
us2.cactussstp.com:81:bvmbsmie:shibby2511
us-chi.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
us2.cactussstp.com:3129:bvmbsmie:shibby2511
us2.cactussstp.com:81:uncpjndo:w77Ebc0h2A
ro-buk.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
lv1.cactussstp.com:81:bvmbsmie:shibby2511
us2.cactussstp.com:8080:uncpjndo:w77Ebc0h2A
us2.cactussstp.com:8080:bvmbsmie:shibby2511
us2.cactussstp.com:8080:hughmuir2:lisamarie11
us9.cactussstp.com:8080:uncpjndo:w77Ebc0h2A
sp1.stealthtunnel.net:6060:o0i6f039le1bozi:62B358D4-5ED7-E14C-A931-1D1381A738E6
us-buf.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
kr-seo.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
us-chi.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
us-atl.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
pt1.cactussstp.com:3129:yefprelf:dr2gsmab
154.9.131.106:45378:matwilland:T68DKKgz7c
it-mil.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
us-nyc.pvdata.host:8080:g2rTXpNfPdcw2fzGtWKp62yH:nizar1elad2
se-kis.pvdata.host:8080:xdTAwxgHVvgQATDpCQExmfYY:Nirvana12
"""


def log(msg):
    print(f"[PROXY] {msg}", flush=True)


async def tg(text):
    try:
        async with httpx.AsyncClient(timeout=30) as c:
            await c.post(
                f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendMessage",
                data={"chat_id": TG_CHAT_ID, "text": text[:4000]},
            )
    except Exception:
        pass


def parse_proxies(raw):
    out = []
    seen = set()
    for line in raw.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        host = port = user = pw = None
        m = re.match(r"^https?://([^:@]+):([^@]+)@([^:]+):(\d+)$", line)
        if m:
            user, pw, host, port = m.groups()
        else:
            m = re.match(r"^([^:@]+):([^@]+)@([^:]+):(\d+)$", line)
            if m:
                user, pw, host, port = m.groups()
            else:
                parts = line.split(":")
                if len(parts) == 4:
                    host, port, user, pw = parts
                elif len(parts) == 2:
                    host, port = parts
                else:
                    continue
        key = f"{host}:{port}:{user}:{pw}"
        if key in seen:
            continue
        seen.add(key)
        out.append({"host": host, "port": port, "user": user, "pw": pw})
    return out


def to_playwright_proxy(p):
    return {"server": f"http://{p['host']}:{p['port']}", "username": p.get("user"), "password": p.get("pw")}


def fmt_proxy(p):
    if p.get("user"):
        return f"{p['host']}:{p['port']}:{p['user']}:{p['pw']}"
    return f"{p['host']}:{p['port']}"


async def test_one(browser, proxy):
    t0 = time.time()
    ctx = None
    try:
        ctx = await browser.new_context(
            proxy=to_playwright_proxy(proxy),
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/139.0.0.0 Safari/537.36"
            ),
            viewport={"width": 1280, "height": 900},
            locale="en-GB",
            timezone_id="Europe/London",
        )
        page = await ctx.new_page()
        resp = await page.goto(TEST_URL, wait_until="domcontentloaded", timeout=TIMEOUT_MS)
        status = resp.status if resp else None
        title = await page.title()
        elapsed = time.time() - t0
        ok = status is not None and status < 400 and "micks" in (title or "").lower()
        return {
            "ok": ok, "status": status, "title": (title or "")[:80],
            "elapsed": round(elapsed, 2), "proxy": fmt_proxy(proxy),
            "error": None if ok else f"status={status} title={(title or '')[:40]}",
        }
    except Exception as e:
        return {
            "ok": False, "status": None, "title": "",
            "elapsed": round(time.time() - t0, 2), "proxy": fmt_proxy(proxy),
            "error": str(e)[:200],
        }
    finally:
        if ctx:
            try:
                await ctx.close()
            except Exception:
                pass


async def main():
    proxies = parse_proxies(RAW)
    log(f"parsed {len(proxies)} unique proxies")
    await tg(f"🚀 proxy test start — {len(proxies)} proxies")

    results = []
    working = []

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox", "--disable-setuid-sandbox",
                "--disable-dev-shm-usage", "--disable-gpu",
                "--disable-blink-features=AutomationControlled",
            ],
        )
        try:
            sem = asyncio.Semaphore(20)

            async def run_one(p, idx):
                async with sem:
                    r = await test_one(browser, p)
                    r["idx"] = idx
                    if r["ok"]:
                        working.append(r)
                        log(f"✓ {idx:03d} {r['proxy']} {r['elapsed']}s")
                        await tg(
                            f"✓ WORKING PROXY\n"
                            f"{r['proxy']}\n"
                            f"status={r['status']} time={r['elapsed']}s\n"
                            f"idx={idx}/{len(proxies)}"
                        )
                    else:
                        log(f"✗ {idx:03d} {r['proxy']} {r.get('error','')[:60]}")
                    return r

            tasks = [run_one(p, i + 1) for i, p in enumerate(proxies)]
            results = await asyncio.gather(*tasks)
        finally:
            await browser.close()

    working.sort(key=lambda r: r.get("elapsed", 999))

    lines = ["=== WORKING PROXIES (sorted by speed) ==="]
    for r in working:
        lines.append(f"✓ {r['proxy']}  {r['elapsed']}s")
    if not working:
        lines.append("none")
    summary = "\n".join(lines)
    log(summary)
    await tg(summary[:4000])

    with open("proxy_results.json", "w") as f:
        json.dump({"working": working, "all": results}, f, indent=2)
    log("saved proxy_results.json")


if __name__ == "__main__":
    asyncio.run(main())
