
import datetime as dt, hashlib, ipaddress, json, re, socket, ssl, time
from urllib.parse import urlparse, quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError
UA="ImperialOSINT/3.0 passive public metadata"
TIMEOUT=8

def normalize_target(value):
    value=value.strip()
    if not value: raise ValueError("Alvo vazio")
    if "://" not in value and not re.match(r"^[0-9a-fA-F:.]+$",value): value="https://"+value
    return value.rstrip("/")
def host_of(target):
    if not target: raise ValueError("Este módulo Web precisa de URL/domínio.")
    host=urlparse(target if "://" in target else "https://"+target).hostname
    if not host: raise ValueError("Hostname inválido")
    return host.encode("idna").decode("ascii")
def fetch(url,method="GET",limit=200000):
    req=Request(url,headers={"User-Agent":UA,"Accept":"*/*"},method=method); start=time.monotonic()
    try:
        with urlopen(req,timeout=TIMEOUT) as r:
            body=r.read(limit).decode("utf-8","replace")
            return {"status":r.status,"url":r.geturl(),"headers":dict(r.headers.items()),"body":body,"bytes":len(body),"seconds":round(time.monotonic()-start,3)}
    except HTTPError as e:
        body=e.read(min(limit,40000)).decode("utf-8","replace")
        return {"status":e.code,"url":e.geturl(),"headers":dict(e.headers.items()),"body":body,"bytes":len(body),"seconds":round(time.monotonic()-start,3)}
    except Exception as e: return {"error":f"{type(e).__name__}: {e}"}
def doh(host,typ):
    r=fetch(f"https://dns.google/resolve?name={quote(host)}&type={quote(typ)}",limit=80000)
    if r.get("error"): return r
    try:
        o=json.loads(r["body"]); return {"Status":o.get("Status"),"AD":o.get("AD"),"Answer":o.get("Answer",[]),"Authority":o.get("Authority",[])}
    except Exception: return {"raw":r["body"][:1500]}
def rdap(host):
    b=fetch("https://data.iana.org/rdap/dns.json",limit=1500000)
    if b.get("error"): return b
    try:
        obj=json.loads(b["body"]); tld=host.rsplit(".",1)[-1].lower(); base=None
        for svc in obj.get("services",[]):
            if tld in [x.lower() for x in svc[0]]: base=svc[1][0].rstrip("/"); break
        if not base:return {"error":"Endpoint RDAP não localizado para o TLD"}
        r=fetch(base+"/domain/"+quote(host),limit=250000)
        return json.loads(r["body"]) if not r.get("error") else r
    except Exception as e:return {"error":str(e)}
def tls(host,mode):
    ctx=ssl.create_default_context()
    with socket.create_connection((host,443),timeout=TIMEOUT) as raw:
        with ctx.wrap_socket(raw,server_hostname=host) as s:
            cert=s.getpeercert(); binary=s.getpeercert(binary_form=True)
            flat=lambda x:[f"{k}={v}" for group in x for k,v in group]
            subj=flat(cert.get("subject",[])); issuer=flat(cert.get("issuer",[]))
            sans=[v for k,v in cert.get("subjectAltName",[]) if k=="DNS"]
            nb,na=cert.get("notBefore"),cert.get("notAfter")
            data={"version":s.version(),"cipher":s.cipher(),"subject":subj,"issuer":issuer,"sans":sans,
                  "notBefore":nb,"notAfter":na,"sha256":hashlib.sha256(binary).hexdigest()}
            if mode=="version":return data["version"]
            if mode=="cipher":return data["cipher"]
            if mode=="validity":return {"notBefore":nb,"notAfter":na}
            if mode=="issuer":return issuer
            if mode=="subject":return subj
            if mode=="sans":return sans
            if mode=="fingerprint":return data["sha256"]
            if mode=="chain":return {"subject":subj,"issuer":issuer,"sans":sans}
            if mode=="sni":return {"sni":host,"connected":True}
            if mode=="support":return {"tls":True,"version":s.version()}
            if mode=="ocsp":return {"available":bool(getattr(s,"ocsp_response",None)),"note":"Pode não ser exposto pelo runtime."}
            if mode=="hostname":return {"hostname":host,"validated":True}
            if mode=="secure":return {"version":s.version(),"cipher":s.cipher()}
            if mode=="selfsigned":return {"likely_self_signed":subj==issuer}
            if mode=="expiry":
                try:
                    exp=dt.datetime.strptime(na,"%b %d %H:%M:%S %Y %Z").replace(tzinfo=dt.timezone.utc)
                    days=(exp-dt.datetime.now(dt.timezone.utc)).days
                    return {"expires":na,"days_remaining":days,"within_30_days":0<=days<=30}
                except Exception:return {"expires":na}
            return data
def run_check(item,target=None):
    kind,arg=item["kind"],item["target"]
    if kind == "utility":
        if arg == "timestamp": return dt.datetime.now(dt.timezone.utc).isoformat()
        if arg == "sha256": return hashlib.sha256(input("Texto local: ").encode()).hexdigest()
        if arg == "urlencode":
            from urllib.parse import quote
            return quote(input("Texto: "))
        if arg == "urldecode":
            from urllib.parse import unquote
            return unquote(input("Texto codificado: "))
        if arg == "urlvalidate":
            value=input("URL para validar: ").strip()
            u=urlparse(value if "://" in value else "https://"+value)
            return {"valid":bool(u.scheme and u.netloc),"normalized":u.geturl()}
        if arg == "idna":
            value=input("Domínio para conversão: ").strip()
            return {"ascii":value.encode("idna").decode("ascii")}
        if arg == "hostlength": return len(input("Hostname: ").strip())
        if arg == "labels": return len(input("Hostname: ").strip().split("."))
        if arg == "compare":
            a=input("Primeiro domínio: ").strip().lower()
            b=input("Segundo domínio: ").strip().lower()
            return {"first":a,"second":b,"same":a==b}
        if arg == "httpsport": return {"https_default_port":443,"note":"Não faz varredura de portas."}
        if arg == "connectivity": return fetch("https://www.google.com",method="HEAD")
        return {"info":"Use a opção Relatórios ou informe os dados solicitados pelo utilitário."}
    host=host_of(target)
    if kind=="rdap_field":
        o=rdap(host); fields={"domain":["ldhName","unicodeName"],"registrar":["entities"],"dates":["events"],"status":["status"],
        "nameservers":["nameservers"],"entities":["entities"],"events":["events"],"public_contacts":["entities"],"secure_dns":["secureDNS"],"handle":["handle"]}
        return {k:o.get(k) for k in fields.get(arg,[]) if k in o} if "error" not in o else o
    if kind=="dns":return doh(host,arg)
    if kind=="subdomain":
        n=arg+"."+host; a=doh(n,"A"); b=doh(n,"AAAA"); ans=a.get("Answer",[])+b.get("Answer",[])
        return {"hostname":n,"exists":bool(ans),"answers":ans}
    if kind=="ipinfo":
        try: ip=ipaddress.ip_address(host)
        except ValueError:
            if arg in ("validate","private","multicast","loopback","version","compressed","exploded","global","network"):raise ValueError("Informe um IP diretamente.")
            infos=socket.getaddrinfo(host,None); ip=ipaddress.ip_address(infos[0][4][0])
        direct={"validate":{"valid":True,"version":ip.version},"private":ip.is_private,"multicast":ip.is_multicast,
        "loopback":ip.is_loopback,"version":ip.version,"compressed":ip.compressed,"exploded":ip.exploded if ip.version==6 else ip.compressed,
        "global":ip.is_global,"network":{"private":ip.is_private,"global":ip.is_global,"reserved":ip.is_reserved,"link_local":ip.is_link_local}}
        if arg in direct:return direct[arg]
        if arg=="reverse":return doh(ip.reverse_pointer,"PTR")
        r=fetch(f"https://ipwho.is/{ip}",limit=60000)
        if r.get("error"):return r
        o=json.loads(r["body"]); fields={"geo":["latitude","longitude"],"asn":["connection"],"org":["connection"],"prefix":["connection"],
        "country":["country","country_code"],"city":["city","region"],"timezone":["timezone"],"postal":["postal"]}
        return {k:o.get(k) for k in fields.get(arg,[]) if k in o}
    if kind=="tls":return tls(host,arg)
    if kind in ("header","http","meta","endpoint","fingerprint"):
        base=target if target.startswith("http") else "https://"+host
        url=base.rstrip("/")+"/"+arg.lstrip("/") if kind=="endpoint" else base
        r=fetch(url)
        if r.get("error"):return r
        if kind=="header":
            h={k.lower():v for k,v in r["headers"].items()}; return {"header":arg,"value":h.get(arg.lower()),"present":arg.lower() in h}
        if kind=="http":return {"status":r["status"],"url":r["url"],"bytes":r["bytes"],"seconds":r["seconds"],"redirected":r["url"]!=base}
        if kind=="endpoint":return {"url":r["url"],"status":r["status"],"content_type":r["headers"].get("Content-Type"),"bytes":r["bytes"],"exists":r["status"]<400}
        if kind=="fingerprint":
            text=(r["body"]+" "+str(r["headers"])).lower()
            terms={"wordpress":["wp-content","wp-includes"],"drupal":["drupal.settings","/sites/default/"],"joomla":["/media/system/","joomla"],
            "nextjs":["__next_data__","/_next/"],"nuxt":["__nuxt","/_nuxt/"],"react":["data-reactroot","react-dom"],
            "angular":["ng-version","ng-app"],"vue":["data-v-","__vue__"],"cloudflare":["cloudflare"],"nginx":["nginx"],
            "apache":["apache"],"iis":["microsoft-iis"],"php":["x-powered-by: php",".php"],"aspnet":["asp.net","x-aspnet-version"],
            "shopify":["cdn.shopify.com","shopify"]}
            hits=[x for x in terms[arg] if x in text]; return {"technology":arg,"signals":hits,"detected":bool(hits)}
        body=r["body"]
        def meta(name):
            patterns=[r"<meta[^>]+(?:name|property)=[\"\x27]{re.escape(name)}[\"\x27][^>]+content=[\"\x27]([^\"\x27]*)",
                      r"<meta[^>]+content=[\"\x27]([^\"\x27]*)[\"\x27][^>]+(?:name|property)=[\"\x27]{re.escape(name)}[\"\x27]"]
            for pat in patterns:
                m=re.search(pat,body,re.I)
                if m:return m.group(1)
            return None
        if arg=="title":
            m=re.search(r"<title[^>]*>(.*?)</title>",body,re.I|re.S);return re.sub(r"\\s+"," ",m.group(1)).strip() if m else None
        if arg=="h1":
            m=re.search(r"<h1[^>]*>(.*?)</h1>",body,re.I|re.S);return re.sub(r"<[^>]+>","",m.group(1)).strip() if m else None
        if arg=="language":
            m=re.search(r"<html[^>]+lang=[\"\x27]([^\"\x27]+)",body,re.I);return m.group(1) if m else None
        if arg=="charset":
            m=re.search(r"<meta[^>]+charset=[\"\x27]?([^\\s\"\x27>]+)",body,re.I);return m.group(1) if m else None
        if arg=="canonical":
            m=re.search(r"<link[^>]+rel=[\"\x27]canonical[\"\x27][^>]+href=[\"\x27]([^\"\x27]+)",body,re.I);return m.group(1) if m else None
        if arg=="favicon":
            m=re.search(r"<link[^>]+rel=[\"\x27](?:shortcut )?icon[\"\x27][^>]+href=[\"\x27]([^\"\x27]+)",body,re.I);return m.group(1) if m else None
        if arg in ("description","robots","generator","viewport"):return meta(arg)
        return meta(arg)
    if kind=="email":
        n=arg.lower()
        qname={"dmarc policy":"_dmarc."+host,"dkim selector default":"default._domainkey."+host,"mta-sts":"_mta-sts."+host,
        "tls-rpt":"_smtp._tls."+host,"autodiscover":"autodiscover."+host,"autoconfig":"autoconfig."+host}.get(n,host)
        qtype="MX" if n in ("mx","smtp banner metadata") else ("CNAME" if n in ("autodiscover","autoconfig") else "TXT")
        q=doh(qname,qtype)
        if n=="spf":
            return {"records":[x for x in q.get("Answer",[]) if "v=spf1" in x.get("data","").lower()]}
        if n=="dmarc policy":
            records=q.get("Answer",[]); txt=" ".join(x.get("data","") for x in records); m=re.search(r"(?:^|;)\\s*p=([^;]+)",txt,re.I)
            return {"records":records,"policy":m.group(1) if m else None}
        return q
    if kind=="utility":
        if arg=="summary":return {"results":"Use a opção Relatórios."}
        if arg in ("json","txt","csv"):return {"format":arg,"note":"Exportação disponível pelo menu Relatórios."}
        if arg in ("categories","errors","empty"):return {"note":"Consulte o relatório exportado."}
        if arg=="url":return target
        if arg=="host":return {"hostname":host,"valid":True}
        if arg=="urlvalidate":return {"valid":bool(urlparse(target).scheme and urlparse(target).netloc)}
        if arg=="timestamp":return dt.datetime.now(dt.timezone.utc).isoformat()
        if arg=="sha256":return hashlib.sha256(input("Texto local: ").encode()).hexdigest()
        if arg=="urlencode":
            from urllib.parse import quote
            return quote(input("Texto: "))
        if arg=="urldecode":
            from urllib.parse import unquote
            return unquote(input("Texto codificado: "))
        if arg=="idna":return {"ascii":host,"unicode":host.encode("ascii").decode("idna")}
        if arg=="httpsport":return {"https_default_port":443,"note":"Nenhuma varredura de portas foi feita."}
        if arg=="hostlength":return len(host)
        if arg=="labels":return len(host.split("."))
        if arg=="compare":
            other=input("Domínio para comparar: ").strip().lower();return {"target_host":host,"other":other,"same":host==other}
        if arg=="connectivity":return fetch("https://"+host,method="HEAD")
    raise ValueError("Implementação não encontrada para esta ferramenta")
