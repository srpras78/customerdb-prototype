import os
import subprocess
import json
from pathlib import Path
import random

PROJECT="sm_customer_intelligence_ultra_demo"

folders=[
"src/components",
"src/pages",
"src/layouts",
"src/dialogs",
"src/data",
"src/charts",
"src/services",
]

regions=["US","EU","APAC"]
core_services=["RMS","SCL","LDK","CLaaS","FIT","ESD","RTU"]
ps_components=["ECP","EPP","ID-Generator","Connector","LKG","Outbound","Payload"]
ems_versions=["5.1","5.0","4.9","4.8"]

customers=[]

for i in range(40):

envs=[]

prod={
"type":"Production",
"emsVersion":random.choice(ems_versions),
"core":random.sample(core_services,random.randint(2,4)),
"ps":[{"name":random.choice(ps_components),"version":"1."+str(random.randint(1,5))}]
}

envs.append(prod)

if random.random()>0.4:
envs.append({
"type":"Dev",
"emsVersion":random.choice(ems_versions),
"core":random.sample(core_services,2),
"ps":[{"name":random.choice(ps_components),"version":"1."+str(random.randint(1,5))}]
})

if random.random()>0.5:
envs.append({
"type":"Stage",
"emsVersion":random.choice(ems_versions),
"core":random.sample(core_services,2),
"ps":[{"name":random.choice(ps_components),"version":"1."+str(random.randint(1,5))}]
})

customers.append({
"oracleId":"ORC"+str(1000+i),
"isvAlias":"Customer"+str(i),
"region":random.choice(regions),
"sso":random.choice([True,False]),
"migrated":random.choice([True,False]),
"rateTier":random.choice(["Gold","Silver","Bronze"]),
"environments":envs
})

mock_data={"customers":customers}

layout="""
import React from "react"

export default function Layout({children}){

return(

<div className="flex h-screen">

<div className="w-64 bg-slate-900 text-white p-5">

<h1 className="text-xl font-bold mb-8">
SM Intelligence
</h1>

<ul className="space-y-3 text-sm">

<li>Dashboard</li>
<li>Customer Deployments</li>
<li>Service Adoption</li>
<li>Analytics</li>
<li>Sales Insights</li>
<li>Settings</li>

</ul>

</div>

<div className="flex-1 flex flex-col">

<div className="bg-white shadow p-3 flex justify-between">

<div className="font-semibold">
Software Monetization Customer Intelligence Platform
</div>

<div>
Leadership Demo
</div>

</div>

<div className="flex-1 overflow-auto bg-gray-100">
{children}
</div>

<div className="bg-gray-200 text-xs p-2 text-center">
Prototype
</div>

</div>

</div>

)

}
"""

dashboard="""
import React from "react"
import data from "../data/customers.json"
import {BarChart,Bar,XAxis,YAxis,Tooltip,PieChart,Pie} from "recharts"

export default function Dashboard(){

const customers=data.customers.length
const prod=data.customers.length
const nonprod=data.customers.reduce((a,c)=>a+(c.environments.length-1),0)
const sso=data.customers.filter(c=>c.sso).length

const emsCount={}

data.customers.forEach(c=>{
c.environments.forEach(e=>{
emsCount[e.emsVersion]=(emsCount[e.emsVersion]||0)+1
})
})

const chartData=Object.keys(emsCount).map(v=>({
version:v,
count:emsCount[v]
}))

const ssoData=[
{name:"SSO Enabled",value:sso},
{name:"No SSO",value:customers-sso}
]

return(

<div className="p-6 space-y-6">

<div className="grid grid-cols-4 gap-4">

<div className="bg-white p-4 shadow">
<div className="text-gray-500 text-sm">Customers</div>
<div className="text-2xl font-bold">{customers}</div>
</div>

<div className="bg-white p-4 shadow">
<div className="text-gray-500 text-sm">Production</div>
<div className="text-2xl font-bold">{prod}</div>
</div>

<div className="bg-white p-4 shadow">
<div className="text-gray-500 text-sm">NonProd</div>
<div className="text-2xl font-bold">{nonprod}</div>
</div>

<div className="bg-white p-4 shadow">
<div className="text-gray-500 text-sm">SSO Enabled</div>
<div className="text-2xl font-bold">{sso}</div>
</div>

</div>

<div className="grid grid-cols-2 gap-6">

<div className="bg-white p-6 shadow">

<h2 className="font-semibold mb-4">
EMS Version Distribution
</h2>

<BarChart width={450} height={250} data={chartData}>
<XAxis dataKey="version"/>
<YAxis/>
<Tooltip/>
<Bar dataKey="count"/>
</BarChart>

</div>

<div className="bg-white p-6 shadow">

<h2 className="font-semibold mb-4">
SSO Adoption
</h2>

<PieChart width={300} height={250}>
<Pie data={ssoData} dataKey="value" nameKey="name" outerRadius={80}/>
</PieChart>

</div>

</div>

</div>

)

}
"""

table="""
import React,{useState} from "react"
import data from "../data/customers.json"

export default function CustomerTable(){

const[expanded,setExpanded]=useState({})
const[query,setQuery]=useState("")

const toggle=(i)=>setExpanded({...expanded,[i]:!expanded[i]})

const filtered=data.customers.filter(c=>
c.isvAlias.toLowerCase().includes(query.toLowerCase())
|| c.oracleId.toLowerCase().includes(query.toLowerCase())
|| c.region.toLowerCase().includes(query.toLowerCase())
)

return(

<div className="p-6">

<input
className="border p-2 mb-4 w-80"
placeholder="Search customers..."
value={query}
onChange={e=>setQuery(e.target.value)}
/>

<table className="w-full bg-white shadow text-sm">

<thead className="bg-gray-100">

<tr>
<th>OracleId</th>
<th>Customer</th>
<th>Region</th>
<th>EMS</th>
<th>SSO</th>
<th>Migrated</th>
<th>Core</th>
<th>PS</th>
</tr>

</thead>

<tbody>

{filtered.map((c,i)=>{

const prod=c.environments.find(e=>e.type==="Production")

return(

<React.Fragment key={i}>

<tr className="border hover:bg-gray-50 cursor-pointer" onClick={()=>toggle(i)}>

<td>{c.oracleId}</td>
<td>{c.isvAlias}</td>
<td>{c.region}</td>
<td>{prod.emsVersion}</td>
<td>{c.sso?"Yes":"No"}</td>
<td>{c.migrated?"Yes":"No"}</td>
<td>{prod.core.length}</td>
<td>{prod.ps.length}</td>

</tr>

{expanded[i] && c.environments
.filter(e=>e.type!=="Production")
.map((env,j)=>(

<tr key={j} className="bg-gray-50 border">

<td></td>
<td>{env.type}</td>
<td>{c.region}</td>
<td>{env.emsVersion}</td>
<td></td>
<td></td>
<td>{env.core.length}</td>
<td>{env.ps.length}</td>

</tr>

))}

</React.Fragment>

)

})}

</tbody>

</table>

</div>

)
}
"""

app="""
import React from "react"
import Layout from "./layouts/Layout"
import Dashboard from "./pages/Dashboard"
import CustomerTable from "./components/CustomerTable"

export default function App(){

return(

<Layout>

<Dashboard/>

<CustomerTable/>

</Layout>

)

}
"""

def create_react():
subprocess.run(["npx","create-react-app",PROJECT,"--template","typescript"])

def create_structure():
for f in folders:
Path(PROJECT+"/"+f).mkdir(parents=True,exist_ok=True)

def create_files():

with open(PROJECT+"/src/data/customers.json","w") as f:
json.dump(mock_data,f,indent=2)

with open(PROJECT+"/src/layouts/Layout.tsx","w") as f:
f.write(layout)

with open(PROJECT+"/src/pages/Dashboard.tsx","w") as f:
f.write(dashboard)

with open(PROJECT+"/src/components/CustomerTable.tsx","w") as f:
f.write(table)

with open(PROJECT+"/src/App.tsx","w") as f:
f.write(app)

def install():
os.chdir(PROJECT)
subprocess.run(["npm","install","recharts","tailwindcss"])

def run():
subprocess.run(["npm","start"])

create_react()
create_structure()
create_files()
install()
run()