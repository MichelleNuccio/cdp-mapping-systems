function start(gl) {
  const {records, landingPoints, basemap, colors} = marineCables;
  const get = id => document.getElementById(id);
  const company = get('company'), system = get('system');
  const sites = [null, ...['Marseille, France', 'Tuas, Singapore'].map(name =>
    landingPoints.find(p => p.name === name))];
  const palette = {Google:colors.Google, Meta:colors.Meta, Microsoft:colors.Microsoft,
    Amazon:colors.Amazon, Shared:'#ffcc65', Other:'#91a3ae', Unknown:'#666b80'};
  function group(r) {
    if (r.companies.length > 1) return 'Shared';
    return r.companies[0] || (r.group === 'Unknown' ? 'Unknown' : 'Other');
  }
  for (const [label,color] of Object.entries(palette)) {
    const row = document.createElement('span');
    row.textContent = '━  '+label;
    row.style.color = color;
    get('legend').append(row);
  }

  // Fit the globe to the shorter side of the available map.
  function worldZoom() {
    return Math.log2(Math.min(get('map').clientWidth,get('map').clientHeight)*0.88/190);
  }
  const world = [-32,24];
  const map = new gl.Map({container:'map',center:world,zoom:worldZoom(),
    style:{version:8,projection:{type:'globe'},sources:{},
      layers:[{id:'ocean',type:'background',paint:{'background-color':'#091926'}}]}});
  map.addControl(new gl.NavigationControl());
  map.addControl(new gl.ScaleControl({unit:'metric'}));
  const popup = new gl.Popup();
  let site = null, visible = [];

  // Assemble GeoJSON in memory so the project also opens from a local file.
  function feature(type,coordinates,properties={}) {
    return {type:'Feature',geometry:{type,coordinates},properties};
  }
  function collection(features) {return {type:'FeatureCollection',features};}
  function add(id,features,paint,type='line',minzoom=0) {
    map.addSource(id,{type:'geojson',data:collection(features)});
    map.addLayer({id,source:id,type,paint,minzoom});
  }
  function inspect(id) {
    const r = visible.find(item => item.id === id);
    system.value = id;
    map.setFilter('highlight',['==',['get','id'],id]);
    get('details').textContent = r ?
      [r.status,r.lengthKm && r.lengthKm.toLocaleString('en')+' km',
       r.owners.join(', ') || 'Owners unknown'].filter(Boolean).join(' · ') : '';
  }
  function update() {
    popup.remove();
    const local = records.filter(r => !site || site.cables.includes(r.id));
    visible = local.filter(r => !company.value || r.companies.includes(company.value));
    const count = company.value ? visible.length : local.filter(r => r.companies.length).length;
    get('summary').textContent = count+' of '+local.length+' systems list '+
      (company.value || 'at least one of the four firms')+'.';
    // Draw the less common ownership categories over the grey routes.
    visible.sort((a,b) => a.companies.length-b.companies.length);
    map.getSource('routes').setData(collection(visible.map(r =>
      feature('MultiLineString',r.routes,{id:r.id,color:palette[group(r)]}))));
    system.replaceChildren(new Option(visible.length ? 'Select a system' : 'No matching cables',''));
    for (const r of [...visible].sort((a,b)=>a.name.localeCompare(b.name))) {
      system.add(new Option(r.name,r.id));
    }
    inspect('');
  }
  map.on('load',()=>{
    add('depth',basemap.contours.map(c=>feature('MultiLineString',c.lines,{m:-c.depth})),
      {'line-color':['step',['get','m'],'#93c8dd',1000,'#5286ae',4000,'#304f78'],'line-width':0.48});
    add('coast',basemap.coastlines.map(l=>feature('LineString',l)),
      {'line-color':'#c3d6e0','line-width':0.8});
    add('routes',[],{'line-color':['get','color'],'line-width':1.55});
    map.addLayer({id:'highlight',source:'routes',type:'line',
      paint:{'line-color':'#fff','line-width':3.5},filter:['==',['get','id'],'']});
    add('ports',landingPoints.map(p=>feature('Point',p.coordinates,
      {name:p.name,count:new Set(p.cables).size})),{'circle-color':'#ffffff',
      'circle-stroke-width':1,'circle-stroke-color':'#102035',
      'circle-radius':['step',['get','count'],2,3,4,8,6]},'circle',3);
    document.querySelectorAll('nav button').forEach((button,i)=>{
      button.onclick = ()=>{
        site = sites[i];
        for (const b of button.parentElement.children) b.setAttribute('aria-pressed',String(b===button));
        map.easeTo({center:site ? site.coordinates : world,zoom:site ? 5 : worldZoom(),duration:650});
        update();
      };
    });
    company.onchange = update;
    system.onchange = ()=>{
      inspect(system.value);
      const r = visible.find(item=>item.id===system.value);
      if (r && !site) map.easeTo({center:r.routes[0][0],zoom:2.6});
    };
    get('depth').onchange = e=>map.setLayoutProperty('depth','visibility',e.target.checked?'visible':'none');
    map.on('click',e=>{
      const {x,y}=e.point;
      const [hit]=map.queryRenderedFeatures([[x-4,y-4],[x+4,y+4]],{layers:['ports','routes']});
      if (!hit) return;
      const p=hit.properties;
      if (hit.layer.id==='ports') {
        popup.setLngLat(e.lngLat).setText(p.name+' · '+p.count+' systems, all owners').addTo(map);
      } else inspect(p.id);
    });
    update();
  });
}
