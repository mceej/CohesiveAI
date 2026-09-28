import json,subprocess,sys,os
KEY=os.environ["LINEAR_API_KEY"]; UID=open("john_uid.txt").read().strip()
TEAM="b3d5ceb5-2aa0-4cf0-91d2-bbc2260885d9"; TODO="367424b2-927e-423d-9180-4781e02b1d68"
client,parent,launch,camps,due3,due7=sys.argv[1:7]
def create(title,due,body):
    q="""mutation($i:IssueCreateInput!){ issueCreate(input:$i){ success issue{ identifier url } } }"""
    v={"i":{"teamId":TEAM,"title":title,"description":body,"assigneeId":UID,"stateId":TODO,"dueDate":due,"priority":3}}
    p=subprocess.run(["curl","-sS","https://api.linear.app/graphql","-H","Authorization: "+KEY,"-H","Content-Type: application/json","--data",json.dumps({"query":q,"variables":v})],capture_output=True,text=True)
    d=json.loads(p.stdout); print(d["data"]["issueCreate"]["issue"]["identifier"],title)
for label,due,what in [("3 days",due3,"Lead burn-down vs daily capacity; bounce rate on the new domains (anything sustained over ~5% = pause and investigate); all mailboxes still passing SMTP/IMAP; first replies — real prospects or vendors pitching back, and anything marked Interested that is actually an auto-reply."),
                       ("1 week",due7,"Reply and interested rate per campaign (a spread between campaigns on shared copy is a targeting signal); bounce trend across the week; uncontacted leads remaining and whether a refill is needed; step 2 follow-ups sending and threading; uncategorised replies read by hand — categorisation has been missing real leads on other accounts.")]:
    body=(f"Post-launch check on the **{client}** onboarding — parent [{parent}](https://linear.app/cohesiveapp/issue/{parent}).\n\n"
          f"**Launch:** {launch}\n\n**Campaigns:** {camps}\n\n**Check:** {what}")
    create(f"{client}: Post-launch check-back ({label}) by {due[5:7]}/{due[8:10]}/{due[:4]}",due,body)
