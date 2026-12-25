import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from car_kit import *
core('Core',[(-2.2,.4,.4,.2,.5),(0,.9,.7,.15,1.1),(2.2,.4,.4,.2,.7)],'plate'); worn('plate',(.2,.03,.02),(.4,.4,.4),.4,1,1)
wheel('WheelF',(.86,-1.5,.36),.36,.29,.245); wheel('WheelR',(.86,1.45,.36),.36,.29,.245); finish('_test')
