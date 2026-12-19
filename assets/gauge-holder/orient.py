"""Place STL copies for slicer setup. No supports or toolpaths included."""
import numpy as np
import trimesh
from zipfile import ZipFile, ZIP_DEFLATED

with ZipFile('slicer-layouts.zip','w',ZIP_DEFLATED) as archive:
    for stem,angle,label in [('holder',45,'45deg'),('fascia',None,'face_down')]:
        m=trimesh.load(stem+'.stl')
        if stem=='holder':
            m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(angle),[0,1,0]))
            m.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[0,0,1]))
        else:
            face=m.facets[np.argmax(m.facets_area)]
            normal=m.face_normals[face[0]]
            assert normal@[-.887237,-.011214,-.461178]>.999
            m.apply_transform(trimesh.geometry.align_vectors(normal,[0,0,-1]))
        m.apply_translation(-m.bounds[0])
        name=stem+'_'+label+'.stl'
        data=m.export(file_type='stl')
        import io
        result=trimesh.load(io.BytesIO(data),file_type='stl')
        print(name,result.extents,result.is_volume)
        assert result.is_volume and result.body_count==1
        archive.writestr(name,data)
