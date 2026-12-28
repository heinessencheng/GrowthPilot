const expData=EMAIL_DATA
let subpage=0,arm=0
function emails(){
 const {sizes,srm,balance,means,results,sub}=expData
 const money=x=>'$'+x.toFixed(3),pp=x=>(100*x).toFixed(3)+' 个百分点',pv=x=>x<.0001?'&lt;0.0001':x.toFixed(4)
 const label=['男装 − 对照','女装 − 对照','男装 − 女装'],metric=['访问率','购买率','人均消费额'],num=(k,x)=>k===2?money(x):(100*x).toFixed(3)+'%'
 let t='<aside>独立案例　·　Hillstrom 2008 随机邮件实验　·　追踪两周，按原分组全员计算。邮件主题指商品类别，未提供用户性别。</aside><div class="switch">'+['实验总览','营销效果','用户增量'].map((s,i)=>'<button class="'+(subpage===i?'on':'')+'" onclick="subpage='+i+';render()">'+s+'</button>').join(' ')+'</div>'
 const summary=table([['指标','无邮件','男装邮件','女装邮件'],['分组人数',...sizes.map(fmt)],...means.map((x,k)=>[metric[k],...x.map(y=>num(k,y))])])
 if(!subpage){
  t+=grid([['实验用户','64,000','三组随机分配'],['购买人数','578','两周内购买'],['分配检验 P',srm.toFixed(3),'预期 1 ∶ 1 ∶ 1'],['最大 |SMD|',Math.max(...balance.map(x=>x[3])).toFixed(3),'可观测基线特征']])
  t+=panel('两周结果 · 含零消费用户',summary)+'<br>'+panel('实验前特征平衡',table([['特征','对照','男装','女装','最大绝对差¹'],...balance.slice(0,5).map((a,i)=>[['距上次购买（月）','年消费（美元）','买过男装','买过女装','新客'][i],...a.map((x,j)=>j===3?x.toFixed(3):i<2?x.toFixed(2):pct(x))])])+'<p>¹ 三组两两标准化均值差的最大绝对值。上方总指标还包含渠道和地区类别。分配比例卡方检验未发现明显异常。</p><small>12 列无空值。文件不含用户 ID，无法核验用户唯一性，保留特征相同的记录。</small>')
 }else if(subpage===1){
  t+='<aside>男装邮件相对无邮件，购买率提高 0.681 个百分点，估计每人多消费 0.770 美元。两个邮件组的购买率均高于对照组。</aside>'
  t+=metric.map((v,k)=>{
   const f=k===2?money:pp
   return panel(v+' · 组间差异','<div class=scroll>'+table([['比较','差值','相对提升','95% 区间','原始 P','Holm P'],...results.slice(3*k,3*k+3).map((r,i)=>[label[i],f(r.d),pct(r.rel),r.ci.map(x=>num(k,x)).join(' – '),pv(r.p),pv(r.adj)])])+'</div><small>'+(k<2?'比例 Z 检验，差值区间按比例显示。':'Welch t 检验。5,000 次 Bootstrap 区间依次为 '+results.slice(6).map(r=>r.boot.map(money).join(' 至 ')).join('、'))+'</small>')
  }).join('<br>')
  t+='<p>9 项双侧检验合并做 Holm 校正，均通过 5% 阈值。区间为逐项 95% 区间，未作同时校正。</p>'+panel('相对无邮件 · 增量销售额与成本上限','<section><label>假设毛利率 %<input id=margin type=number min=0 max=100 value=40 oninput="economics()"></label><label>每封成本（美元）<input id=fee type=number min=0 step=any value=0.1 oninput="economics()"></label></section><div id=impact></div><small>人均消费差 × 实验组人数估计增量销售额。利润只扣邮件费用，未提供真实成本。</small>')
 }else{
  t+='<aside>12 个交互检验经 Holm 校正后均未达 5% 显著性水平。可提出下一轮实验假设，现有证据不足以排除某一人群。</aside>'+panel('购买率增量 · 相对无邮件','<select id=arm onchange="arm=+this.value;render()"><option value=0>男装邮件</option><option value=1 '+(arm?'selected':'')+'>女装邮件</option></select><p>每行按实验前条件分两层。条长表示购买率增量，满轴为 1 个百分点。括号内为邮件组 / 对照组人数。</p>'+['距上次购买 ≤6 月|超过 6 月','历史消费 ≥200 美元|低于 200 美元','买过男装|未买过男装','买过女装|未买过女装','新客|非新客','Web 渠道|其他渠道'].map((s,i)=>{
   let r=sub[2*i+arm]
   return '<hr>'+s.split('|').map((v,j)=>{let [a,b,d]=r.vals[j];return '<section>'+v+'（'+fmt(a)+' / '+fmt(b)+'）<em>'+pp(d)+'</em></section>'+bar(d*10000)}).join('')+'<small>层间增量差检验　P '+pv(r.p)+'　Holm P '+pv(r.adj)+'</small>'
  }).join(''))
 }
 $('view').innerHTML=t
 if(subpage===1)economics()
}
function economics(){
 const g=$('margin').valueAsNumber,k=$('fee').valueAsNumber
 $('impact').innerHTML=!(g>=0&&g<=100&&k>=0&&k<=1e8)?'请检查毛利率和成本':table([['邮件','增量销售额','盈亏平衡成本/封','模拟增量利润'],...expData.results.slice(6,8).map((r,i)=>[i?'女装':'男装','$'+r.total.toFixed(2),'$'+(r.d*g/100).toFixed(3),'$'+(r.total*g/100-k*expData.sizes[i+1]).toFixed(2)])])
}
