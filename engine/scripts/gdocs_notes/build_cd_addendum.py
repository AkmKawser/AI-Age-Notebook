"""Append-only 'Addendum A. Deployment Tools Compared (Tool-Neutral)' for note 0.3.
Usage: python build_cd_addendum.py A <endIndex>  |  python build_cd_addendum.py B <readfile> <firstNewIndex>"""
import sys, json
import build_cicd_addendum as m
m.CODE = {
"push": "deploy:\n  needs: test\n  runs-on: ubuntu-latest\n  steps:\n    - run: kubectl set image deployment/web web=registry.example.com/web:${{ github.sha }}",
"argo": "apiVersion: argoproj.io/v1alpha1\nkind: Application\nmetadata:\n  name: web\nspec:\n  project: default\n  source:\n    repoURL: https://git.example.com/web-config.git\n    targetRevision: main\n    path: k8s\n  destination:\n    server: https://kubernetes.default.svc\n    namespace: web\n  syncPolicy:\n    automated: {prune: true, selfHeal: true}",
"roll": "spec:\n  strategy:\n    canary:\n      steps:\n        - setWeight: 5\n        - pause: {duration: 10m}\n        - setWeight: 50\n        - pause: {duration: 10m}",
}
T1 = (["Tool", "Model", "Runs where", "Best for", "Main trade-off"], [108, 92, 112, 168, 168], [
 ["CI tool deploy job (GitHub Actions, GitLab CI/CD, Jenkins)", "Push", "The CI service", "Simple apps and a few servers", "Deploy credentials live in the CI tool"],
 ["Argo CD, Flux", "Pull (GitOps)", "Inside Kubernetes", "Kubernetes apps with Git as the record", "Kubernetes only"],
 ["Argo Rollouts, Flagger", "Pull, adds canary and blue-green", "Inside Kubernetes", "Gradual traffic shifts with automatic rollback", "Needs a traffic router and metrics"],
 ["Spinnaker", "Push, multi-cloud", "Your own servers or cluster", "Large teams deploying to several clouds", "Heavy to run and maintain"],
 ["AWS CodeDeploy, Google Cloud Deploy, Azure DevOps release pipelines", "Push, managed", "That cloud", "Apps already living in that cloud", "Cloud lock-in"],
 ["Octopus Deploy, Harness", "Push, dedicated product", "Hosted or your own servers", "Many environments, approvals and audits", "One more product and licence"],
 ["Ansible or shell scripts over SSH", "Push", "A laptop or CI runner", "A few VMs and small teams", "You build checks and rollback yourself"],
 ["Netlify, Render, Cloud Run", "Managed, starts on a Git change", "The host", "Simple sites and containers", "Limited control over the strategy"],
])
T2 = (["Situation", "Pick", "Why"], [210, 150, 288], [
 ["Kubernetes, and Git should be the record of what runs", "Argo CD or Flux", "The cluster is pulled back to the state in Git ⟦drift: when the live system no longer matches what was approved⟧"],
 ["Kubernetes, and you want a gradual rollout with automatic rollback", "Add Argo Rollouts or Flagger", "Traffic moves in steps while metrics are watched"],
 ["A few virtual machines or one server", "A CI deploy job or Ansible", "Simple and enough at this size"],
 ["Every service lives in one cloud", "That cloud's deploy service", "Native permissions and rollback features, at the cost of lock-in"],
 ["Many environments, approvals and audit needs", "Octopus Deploy, Harness or Spinnaker", "Promotion and approval flows are built in"],
 ["Static site or small app on a managed host", "The host's built-in deploy", "No deployment tool to run"],
])
m.BLOCKS = [
 ("h2", "Addendum A. Deployment Tools Compared (Tool-Neutral)"),
 ("p", "Sections 1 to 22 above explain deployment strategies (rolling, blue-green, canary) without tying them to one product. This addendum adds the missing piece: «which tools carry out a deployment» and how to choose one. That is, a strategy is the plan, and a tool is the machine that follows the plan."),
 ("p", "This addendum was added later so the note also shows the tool side. Nothing above it was changed."),
 ("h3", "A.1 Push or pull: the first choice"),
 ("p", "In a «push» deployment the pipeline logs in to the target and sends the new version. In a «pull» deployment an agent inside the target watches a Git repository and applies changes by itself ⟦GitOps: Git holds the desired state and a tool keeps the live system equal to it⟧. By this I mean, push says the pipeline delivers, and pull says the environment fetches."),
 ("img", "cd03_n1.png", 411, 210),
 ("h3", "A.2 The main tools at a glance"),
 ("p", "The table groups the common choices by model. «The model decides where the deploy credentials live» and who notices when the live system drifts from Git. That is, a push tool holds the keys outside the cluster, while a pull tool keeps them inside."),
 ("tbl", T1),
 ("h3", "A.3 The same release in three tools"),
 ("p", "The first snippet pushes a new image with a CI job. The second lets Argo CD pull the desired state from Git. The third adds a canary plan, which sends 5 percent of traffic to the new version, waits, then raises it to 50 percent. That is, the strategy from sections 1 to 22 becomes a few lines of configuration."),
 ("lab", "Push with a CI job (GitHub Actions syntax)"), ("code", "push"),
 ("lab", "Pull with Argo CD (file application.yaml)"), ("code", "argo"),
 ("lab", "Canary plan in Argo Rollouts (inside a Rollout resource)"), ("code", "roll"),
 ("h3", "A.4 How to choose"),
 ("p", "Decide the strategy and the rollback rule first, then pick «the tool that can carry them out» in the place where your app runs. That is, a tool without a safe rollback is the wrong tool, however popular it is."),
 ("img", "cd03_n2.png", 411, 205),
 ("tbl", T2),
 ("h3", "A.5 Mistakes to avoid"),
 ("p", "«Choosing the tool before the strategy.» Write down rolling, blue-green or canary and the rule for rolling back, then check that the tool supports it. That is, the plan comes first and the product second."),
 ("p", "«Deploying by hand from a developer laptop.» Every release should come from the pipeline or the Git repository, so it is repeatable and has a record. By this I mean, nobody should need to remember which commands were typed."),
 ("h3", "A.6 Check yourself"),
 ("p", "Question: your team runs on Kubernetes and a deployment stopped halfway. Why can a pull tool such as Argo CD repair it without a new pipeline run? Answer: «the agent keeps comparing the cluster with Git» and applies the difference, so the cluster returns to the state stored in Git."),
 ("h3", "A.7 References"),
 ("ref", "[3] Argo Project, Argo CD documentation ", "(argo-cd.readthedocs.io)", " — GitOps continuous delivery for Kubernetes."),
 ("ref", "[4] Argo Project, Argo Rollouts documentation ", "(argo-rollouts.readthedocs.io)", " — canary and blue-green rollouts."),
 ("ref", "[5] Flux project, Flux documentation ", "(fluxcd.io/docs)", " — GitOps toolkit for Kubernetes."),
 ("ref", "[6] Spinnaker project, Spinnaker documentation ", "(spinnaker.io/docs)", " — multi-cloud continuous delivery."),
]
if __name__ == "__main__":
    if sys.argv[1] == "A":
        R = m.phaseA(int(sys.argv[2])); out = "SM_A3.json"
    else:
        R = m.phaseB(sys.argv[2], int(sys.argv[3])); out = "SM_B3.json"
    open(m.SP + "/" + out, "w", encoding="utf-8").write(json.dumps(R, ensure_ascii=False, separators=(",", ":")))
    print(len(R), "requests ->", out)
