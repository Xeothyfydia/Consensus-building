from ctypes import *
import numpy as np
import ctypes.util
lib=CDLL(ctypes.util.find_library('netcdf'))
def data(path):
 n=c_int()
 assert lib.nc_open(path.encode(),0,byref(n))==0
 def num(i,k):
  a=c_double()
  assert lib.nc_get_att_double(n,i,k.encode(),byref(a))==0
  return a.value
 def attr(k):
  a=create_string_buffer(256)
  assert lib.nc_get_att_text(n,-1,k.encode(),a)==0
  return a.value.decode()
 def dim(i):
  a=c_size_t()
  assert lib.nc_inq_dimlen(n,i,byref(a))==0
  return a.value
 def arr(i,shape,ty='f'):
  a=np.empty(shape,dtype=ty)
  assert lib.nc_get_var(n,i,c_void_p(a.ctypes.data))==0
  return a
 la=arr(1,dim(2));lo=arr(2,dim(1))
 z=arr(3,(len(la),len(lo)),'h')
 fill=num(3,'_FillValue');scale=num(3,'scale_factor')
 issued=attr('date_issued')
 lib.nc_close(n)
 w=np.cos(np.deg2rad(la.astype(float)))
 def mean(a,b):
  good=a!=fill
  return (np.where(good,a,0).sum(axis=1)@b)*scale/(good.sum(axis=1)@b)
 trop=abs(la)<5
 return issued,mean(z,w),mean(z[trop][:,(lo>-170)&(lo<-120)],w[trop])
