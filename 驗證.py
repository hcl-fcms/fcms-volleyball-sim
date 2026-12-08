from playwright.sync_api import sync_playwright
from pathlib import Path
import json
root=Path('/home/workspace/School-Operations/郭怡雅/Math-PE-Assets/體育/課堂與教學/奇蹟體感排球_除錯版')
source=(root/'奇蹟排球_修正版.html').read_text()
checks=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1280,'height':900})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((root/'奇蹟排球_修正版.html').as_uri())
 page.locator('#startHoldBtn').hover();page.mouse.down();page.wait_for_timeout(150);page.mouse.up();assert page.locator('#setupScreen').is_visible();checks.append('短按不開始')
 page.locator('#startHoldBtn').hover();page.mouse.down();page.wait_for_timeout(720);page.mouse.up();assert page.locator('#gameScreen').is_visible();checks.append('長按開始')
 size=page.locator('#gameCanvas').evaluate('(c)=>({w:c.width,h:c.height,cw:c.clientWidth,ch:c.clientHeight})');assert size['w']==size['cw'] and size['h']==size['ch'];checks.append('顯示舞台後量度畫布')
 cam=page.locator('#miniCamBox').bounding_box();handle=page.locator('#miniCamDragHandle').bounding_box();page.mouse.move(handle['x']+30,handle['y']+10);page.mouse.down();page.mouse.move(handle['x']-60,handle['y']+60,steps=8);page.mouse.up();moved=page.locator('#miniCamBox').bounding_box();assert abs((moved['x']-cam['x'])+90)<3 and abs((moved['y']-cam['y'])-50)<3;checks.append('拖曳相對移動正確')
 before=page.locator('#miniCamBox').bounding_box();page.locator('#miniCamGrowBtn').click();after=page.locator('#miniCamBox').bounding_box();assert after['width']>before['width'];checks.append('縮放不觸發拖曳')
 page.locator('#stopGameBtn').click();assert page.locator('#resultScreen').is_visible();checks.append('手動停止')
 page.locator('#playAgainBtn').click();assert page.locator('#scoreDisplay').inner_text()=='0';checks.append('重新開始清零')
 page.screenshot(path=str(root/'桌面遊戲預覽.png'))
 page.locator('#stopGameBtn').click();page.locator('#backToSetupBtn').click();page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(root/'手機設定預覽.png'),full_page=True);checks.append('390px 手機設定無橫向溢出')
 page.locator('#startHoldBtn').focus();page.keyboard.down('Enter');page.wait_for_timeout(720);page.keyboard.up('Enter');assert page.locator('#gameScreen').is_visible();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(root/'手機遊戲預覽.png'),full_page=True);checks.append('鍵盤長按開始及手機遊戲無橫向溢出')
 instrument=source.replace('selection();\n})();','selection(); window.__test={state,start,stop,update,swing,feedback,pause,loop,motion,disableCamera,config};\n})();')
 page.set_content(instrument);page.evaluate('__test.start();cancelAnimationFrame(1)')
 page.evaluate('''()=>{const t=__test,s=t.state;Object.assign(s.ball,{active:true,x:.5,y:.4,z:.1,vz:-.42});s.player.swingCooldown=0;t.swing();if(s.score!==1)throw Error('first hit');s.player.swingCooldown=0;t.swing();if(s.score!==1)throw Error('duplicate score');}''');checks.append('同一去球不重複計分')
 page.evaluate('''()=>{const t=__test,s=t.state;t.start();Object.assign(s.ball,{active:true,x:.5,y:.4,z:.719,vz:.48,vx:0,vy:0});s.ai.x=.5;let n=0;const old=Math.random;Math.random=()=>{n++;return .99};for(let i=0;i<5;i++)t.update(.05);Math.random=old;if(n!==1)throw Error('AI trials '+n);}''');checks.append('AI 每次過線只抽一次機率')
 page.evaluate('''()=>{const t=__test,s=t.state;t.start();s.elapsedTime=29.99;s.timeLeft=30.01;t.update(.02);if(!s.isResting||s.elapsedTime!==30)throw Error('rest boundary');t.loop(performance.now()+1000);if(s.elapsedTime!==30||s.restTimeLeft>=2)throw Error('rest timing');t.start();for(let i=0;i<1300&&s.screen==='playing';i++){if(s.isResting){s.isResting=false;continue;}t.update(.05);}if(s.screen!=='result'||s.timeLeft!==0||Math.abs(s.elapsedTime-60)>.001)throw Error('end timing');}''');checks.append('30 秒小休凍結活動時間；60 秒結束')
 page.evaluate('''()=>{const t=__test,s=t.state;t.start();s.player.activeIndex=1;s.player.motionLevel=90;s.score=17;t.start();if(s.score!==0||s.player.activeIndex!==0||s.player.motionLevel!==0)throw Error('reset');t.pause();const before=s.timeLeft;t.update(.05);if(s.timeLeft!==before)throw Error('paused timer');}''');checks.append('重玩清除狀態；暫停凍結時間')
 page.evaluate("__test.feedback('舊提示','celebrate')");page.wait_for_timeout(800);page.evaluate("__test.feedback('新提示','egg')");page.wait_for_timeout(750);assert page.locator('#feedbackBanner').is_visible();page.wait_for_timeout(800);assert not page.locator('#feedbackBanner').is_visible();checks.append('新提示不受舊 timeout 影響')
 page.evaluate('''()=>{const t=__test,s=t.state;t.start();Object.assign(s.ball,{active:true,x:.5,y:.75,z:.5,vz:0,vx:0,vy:5});for(let i=0;i<100;i++)t.update(.05);if(s.ball.y<.12||s.ball.y>.76)throw Error('vertical bounds');}''');checks.append('排球垂直位置保持可見範圍')
 page.evaluate('''async()=>{let stopCount=0;const track={stop(){stopCount++},addEventListener(){}};const fake={getTracks(){return[track]},getVideoTracks(){return[track]}};Object.defineProperty(navigator,'mediaDevices',{configurable:true,value:{getUserMedia:async()=>fake}});const video=document.getElementById('miniCamVideo');Object.defineProperty(video,'srcObject',{configurable:true,writable:true,value:null});video.play=async()=>{};document.getElementById('enableCameraBtn').click();await new Promise(r=>setTimeout(r,10));if(!__test.state.cameraActive)throw Error('camera start');if(video.getBoundingClientRect().right>0)throw Error('real image visible');__test.stop('test');if(stopCount!==1||__test.state.cameraActive)throw Error('camera cleanup');}''');checks.append('模擬鏡頭啟用、隱藏影像及停止串流')
 assert not errors,errors
 checks.append('瀏覽器未捕捉到 JavaScript 未處理例外')
 browser.close()
report={'passed':len(checks),'checks':checks,'limits':['實機鏡頭、手機音訊、實際體感靈敏度未測試','鏡頭生命週期以模擬串流驗證','測試版重新整理為無外部依賴的整合版本，非原檔逐行保留']}
(root/'驗證結果.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False,indent=2))
