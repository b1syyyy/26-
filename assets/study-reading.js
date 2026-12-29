// 数据库课后习题：点击选项立即判对错并展开解析。
(function(){
  function bindGroups(root){
    (root||document).querySelectorAll('.dbhw-ch .dbhw-q').forEach(function(q){
      if(q.dataset.hwBound==='1')return;q.dataset.hwBound='1';
      var buttons=q.querySelectorAll('button.dbhw-opt[data-k]');
      if(!buttons.length)return;
      buttons.forEach(function(b){
        b.addEventListener('click',function(){
          var want=q.querySelector('.dbhw-ref>b');
          var ans=want?want.textContent.replace(/[^A-D]/g,''):'';
          if(ans.length!==1)return;
          var picked=b.dataset.k,ok=picked===ans;
          buttons.forEach(function(x){x.classList.remove('ok','no');x.setAttribute('aria-pressed','false');});
          b.classList.add(ok?'ok':'no');b.setAttribute('aria-pressed','true');
          if(!ok){q.querySelectorAll('button.dbhw-opt[data-k]').forEach(function(x){if(x.dataset.k===ans){x.classList.add('ok');x.setAttribute('aria-pressed','true');}});}
          var det=q.querySelector('.dbhw-ans');if(det)det.open=true;
          q.dataset.hwChosen=picked;
        });
      });
    });
  }
  bindGroups(document);
  // 移动端JavaWeb...原选项、精选题由各自脚本处理；本段仅绑定课后作业的 button.dbhw-opt。
})();
