"""Bring the four stand-in bodies from Driving Lab 2 into this place as ReplicatedStorage.CarBodies."""
import sys,os,runpy,shutil
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/../../DrivingLab2/build'
import studio
class Here(studio.Studio):
    def lua(s,code,dm='Edit'): return super().lua(code.replace('FindFirstChild("Kit")','FindFirstChild("CarBodies")').replace('kit.Name="Kit"','kit.Name="CarBodies"'),dm)
studio.Studio=Here
if not os.path.exists(H+'/models.json'): shutil.copy(D+'/models.json',H+'/models.json')
os.chdir(D); sys.argv=['kitin.py',*(sys.argv[1:] or ['asti','kiri','tiara','riverside','cone'])]; runpy.run_path('kitin.py')
