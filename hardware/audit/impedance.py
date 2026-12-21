"""Approximate odd-mode impedance. Python 3, NumPy and SciPy.
Dimensions in micrometres. Left edge is the virtual ground between traces.
The bottom conductor is ground. The far boundaries use zero normal flux.
Solve the electrostatic problem twice, with air and with the dielectric stack.
"""
import numpy as np,scipy.sparse as sp
def solve(w,g,er=4.1,step=5):
 x,y=np.meshgrid(np.arange(0,1101,step),np.arange(0,905,step))
 ix=np.arange(x.size).reshape(x.shape)
 metal=(x>=g/2)&(x<=g/2+w)&(y>=100)&(y<=135)
 free=~(metal|(x==0)|(y==0))
 lo=np.r_[ix[:,:-1].flatten(),ix[:-1,:].flatten()];hi=np.r_[ix[:,1:].flatten(),ix[1:,:].flatten()]
 mid=lambda a:(a.ravel()[lo]+a.ravel()[hi])/2
 h=mid(y);a=mid(x)
 e=np.where(h<100,er,np.where(h==100,(er+3.5)/2,np.where((h<120)|((a>=g/2-10)&(a<=g/2+w+10)&(h<145)),3.5,1)))
 def C(e):
  A=sp.coo_matrix((np.r_[e,e,-e,-e],(np.r_[lo,hi,lo,hi],np.r_[lo,hi,hi,lo])),shape=(x.size,x.size)).tocsr()
  V=metal.ravel().astype(float);F=free.ravel()
  V[F]=sp.linalg.spsolve(A[F,:][:,F],-(A@V)[F])
  return V@(A@V)
 return 2*376.73/(C(np.ones_like(e))*C(e))**.5

if __name__ == "__main__":
    for name, width, gap in [("USB", 150, 150), ("Ethernet", 130, 200)]:
        print(name, width, gap, round(solve(width, gap), 2), "ohms")
