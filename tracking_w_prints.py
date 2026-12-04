"""
Perform 2-3 and 3-2 moves while tracking how edges are relabelled.
"""
from regina import *
from tetRenum import tetRenumbering, tetIndexRenumbering



def twoThreeTracking( triangle ):
    """
    Performs a 2-3 move about the given triangle, and returns a dictionary rE
    and rF that tracks how edges and faces were relabelled as a result of this
    move.

    If the requested move is not legal, then triangle.triangulation() is left
    entirely untouched, and this routine returns None.

    Otherwise, if the move is legal, then this routine directly modifies the
    triangulation T := triangle.triangulation(). The returned dictionary rE
    is structured as follows:
    --> For each edge e with index i in T before the move, r[i] will be the 
        index of edge e in T *after* performing the move. 
    --> A 2-3 move also always creates a new edge, and r[-1] will give the 
        index of this new edge.
    The returned dictionary rF is structured as follows:
    --> For each face f with index i in T before the move, r[i] will be the
        index of face f in T *after* performing the move. If r[i]= -1, this
        indicates that the face was destroyed by the move
    --> A 2-3 move also always creates three new faces, and r[i] will give the
        index of these new faces, where i is the largest negative index that 
        is not already tracked by the reference labelling (typically, this
        will mean that i is -1, -2, and -3).

    If triangle.triangulation() is currently oriented, then this orientation
    will be preserved by the requested 2-3 move.
    """
    tri = triangle.triangulation()
    faceNum = triangle.index()

    ## Is the requested 2-3 move legal?
    #NOTE Triangulation3.hasPachner(f) was introduced in Regina 7.4. In older
    #       versions of Regina, equivalent functionality (checking eligibility
    #       of the move, but not performing it) was provided by
    #       Triangulation3.pachner( f, True, False ).
    if not tri.hasPachner(triangle):
        return None

    ## record the tetrahedra and gluings adjacent to given input triangle face
    # doomedTets will be the two tetrahedra that are killed by the 2-3 move
    # they are joined by face 'triangle" though there is possibly another gluing
    # that joins the two. 
    # Verts will indicate how the vertices of each tet are labeled
    doomedTets = []
    verts = []
    for emb in triangle.embeddings():
        doomedTets.append( emb.simplex() )
        verts.append( emb.vertices() )

    for simp in doomedTets:
            print(simp.index())

    print(" ")
    print(verts)
    ### write verts[i][j] as vij for j in {0,1,2}
    ### let k= (j+1)%3 and l= (j-1)%3

    ###               doomedTet0                                 survive+1
    ###                _________                                 _________
    ###              ,'\       /`.                             ,'\`.   ,'/`.
    ###            ,'   \ v03 /   `.                         ,'   \ `03 /   `. 
    ###          ,'      \   /      `.                     ,'      \ | /      `.
    ###         / \       \ /       / \                   /|\       \|/       /|\
    ###        /v0j\       *       /v0l\                 / | \       *       / | \
    ###       /    _\..... | ...../_    \               /  |00\..... | ...../02|  \ 
    ###      /_--"" /      *      \ ""--_\             /00,'  /      *      \  `.02\
    ###      \`.v1j/      / \      \v1l,'/      `.     \`.|  /      /|\      \  |,'/ 
    ###       \ `./      /   \      \,' /    -----}     \ `./      / | \      \,' /
    ###        \ /`.    / v0k \    ,'\ /        ,'       \|/`.    /  |  \    ,'\|/
    ###         \   `. /       \ ,'   /                   \   `. /   |   \ ,'   /
    ###          \    `---------'    /                     \    * 01 | 01 *    /
    ###           \    \       /    /                       \    \   |   /    /
    ###            \    \ v1k /    /             survive+2   \    \  |  /    /  survive+0
    ###             \    \   /    /                           \    \ | /    /  
    ###              \    \ /    /                             \    \|/    /
    ###               \    *    /                               \    *    /
    ###   doomedTet1   \...|.../                                 \...|.../
    ###                 \  |  /                                   \`.|.'/
    ###                  \v13/                                02   \ | /  00
    ###                   \|/                                       \|/
    ###                    *                                         *
    ###                                                              01
    ###         tet survive+j
    ###           ____ 03
    ###           |\  `.
    ###           | \    `. 
    ###           |  \      `.
    ###           |   \        `.
    ###           |    \          `.
    ###           |     \            ` . 0 (j-1)%3
    ###           |      \          ,  / 
    ###           |       \     , '  ,'  
    ###           |        \, '     /
    ###           |     0(j+1)%3   /
    ###           |        /     .' 
    ###           |       /     /
    ###           |      /    .' 
    ###           |     /    /
    ###           |    /   .'   
    ###           |   /   /
    ###           |  /  .' 
    ###           | /  /
    ###           |/_.'
    ###           0j 

    
    # doomIndex will indicate how the surviving tetrahedra are numbered. Any tet 
    # in doomedTets will be renumbered as "None"
    tetReIndex = tetRenumbering(doomedTets)
    survive = tri.size() - 2

    ## Find the gluings before altering the triangulation
    gluings = [] 
    # doomGlu is the gluing of the face getting killed by the move
    # verts[0][3] is used due to the labeling from the above diagram
    triGlu = doomedTets[0].adjacentGluing( verts[0][3] )

    for j in range(3):
        jj = (j+1)%3
        # This is a new inner gluing between tet survive+j and tet survive+jj
        gluings.append( ( survive+j,  verts[0][jj], survive+jj, Perm4( verts[0][j], verts[0][jj] ) ) ) 
        # print("TYPE 0", "j=", j, "jj=", jj, "glued", survive+j,  verts[0][jj], survive+jj, Perm4( verts[0][j], verts[0][jj] ))
        ## Glue triangle verts[0][j] of survive+j.
        # oldAdjTet is the tet glued to doomedTet[0] by face verts[0][j]
        oldAdjTet = doomedTets[0].adjacentSimplex( verts[0][j] )
        if oldAdjTet is not None:
            # oldAdjTet should NEVER be none for a triangulation without boundary
            # oldGlu is a permutation how how doomedTet[0] is glued to oldAdjTet on face verts[0][j]
            oldGlu = doomedTets[0].adjacentGluing( verts[0][j] )
            try:
                i = doomedTets.index(oldAdjTet)
            except ValueError:
                # This means we are gluing to a tetrahedron that survives, called newAdjTet
                newAdjTet = tetReIndex[ oldAdjTet.index() ]
                gluings.append( (survive+j, verts[0][j], newAdjTet, oldGlu))
                # print("TYPE 1 - ValueERROR", "j=", j, "jj=", jj, "glued", survive+j,  verts[0][j], newAdjTet, oldGlu)
            else:
                # Gluing to a doomed tet, so should glue to a new tet
                jjj = verts[i].inverse()[ oldGlu[ verts[0][j] ] ] 
                # Do gluing if haven't already from the other side
                if jjj >= j:
                    if i == 0:
                        # We need to glue face verts[0][jjj] of tet survive+jjj
                        # By construction, this has the same vertex labeling as face verts[0][jjj]
                        # of doomedTet[0] so the new gluing perm is just same as oldGlu
                        gluings.append( ( survive+j,  verts[0][j], survive+jjj, oldGlu ))
                        # print("TYPE 2 - survive i=0", "j=", j, "jj=", jj, "jjj=", jjj, "glued", survive+j,  verts[0][j], survive+jjj, oldGlu)
                    else:
                        # i == 1
                        # newGlu needs manipulating since right diagram above only uses verts[0]
                        # oldGlu previously described gluing of face verts[i][jjj] of doomedTet[i]
                        # now rewrite to describe gluing of tet survive+jjj

                        # We need to glue face verts[0][3] of tet survive+jjj
                        # This does NOT have the same vertex labeling as face verts[1][jjj]
                        # of doomedTet[1] so we translate from one labeling to the other by 
                        # composing oldGlu with the following perms:
                        ###                                                                     oldGlu
                        ###   verts[1][3]   verts[1][jjj]   verts[1][(jjj+1)%3]    verts[1][(jjj-1)%3]
                        ###           \      /                     |                      |
                        ###            \    /                      |                      |
                        ###             \  /                       |                      |
                        ###              \                         |                      |     Perm4(verts[1][3], verts[1][jjj])  
                        ###               \                        |                      |
                        ###             /  \                       |                      |
                        ###            /    \                      |                      |
                        ###           /      \                     |                      |
                        ###   verts[1][3]   verts[1][jjj]   verts[1][(jjj+1)%3]    verts[1][(jjj-1)%3]
                        ###         |             |                |                      |
                        ###         |             |                |                      |
                        ###         |             |                |                      |     TriGlu.inverse()
                        ###         |             |                |                      |
                        ###         |             |                |                      |
                        ###   verts[0][3]   verts[0][jjj]   verts[0][(jjj+1)%3]    verts[0][(jjj-1)%3]
                       
                        newGlu = ( triGlu.inverse() * Perm4( verts[1][3], verts[1][jjj] ) * oldGlu )
                        gluings.append( ( survive+j, verts[0][j], survive+jjj, newGlu ) )
                        # print( "TYPE 3 - survive i=1", "j=", j, "jj=", jj, "jjj=", jjj, "glued", survive+j,  verts[0][j], survive+jjj, newGlu)
        ## Glue triangle verts[0][3] of survive+j.
        # oldAdjtet is the tet glued to doomedTet[1] by face verts[1][j]
        oldAdjTet = doomedTets[1].adjacentSimplex( verts[1][j] )
        if oldAdjTet is not None:
            # oldAdjTet should NEVER be none for a triangulation without boundary
            # oldGlu is a permutation how how doomedTet[1] is glued to oldAdjTet on face verts[1][j]
            oldGlu = doomedTets[1].adjacentGluing( verts[1][j] )
            try:
                i = doomedTets.index(oldAdjTet)
            except ValueError:
                # We are gluing to a tetrahedron that survives, called newAdjTet
                newAdjTet = tetReIndex[ oldAdjTet.index() ]
                newGlu = oldGlu * Perm4( verts[1][3], verts[1][j] ) * triGlu
                gluings.append(
                        ( survive+j, verts[0][3], newAdjTet, newGlu ) )
                # print( "TYPE 4 - VALUEerror", "j=", j, "jj=", jj, "glued", survive+j, verts[0][3], newAdjTet, newGlu)
            else:
                # We are gluing to a doomed tetrahedron, which means that we
                # are actually supposed to glue to one of the new tetrahedra.
                jjj = verts[i].inverse()[ oldGlu[ verts[1][j] ] ]

                # Do the gluing if we haven't already done it from the other
                # side.
                if jjj > j:
                    if i == 0:
                        newGlu = ( oldGlu *
                                Perm4( verts[1][3], verts[1][j] ) *
                                triGlu )
                        gluings.append(
                                ( survive+j, verts[0][3],
                                    survive+jjj, newGlu ) )
                        # print( "TYPE 5 - OtherSide", "j=", j, "jj=", jj, "jjj=", jjj, "glued", survive+j, verts[0][3], survive+jjj, newGlu)
                    else:
                        newGlu = ( triGlu.inverse() *
                                Perm4( verts[1][3], verts[1][jjj] ) *
                                oldGlu *
                                Perm4( verts[1][3], verts[1][j] ) *
                                triGlu )
                        gluings.append(
                                ( survive+j, verts[0][3],
                                    survive+jjj, newGlu ) )
                        # print( "TYPE 6 - OtherSIDE", "j=", j, "jj=", jj, "jjj=", jjj, "glued", survive+j, verts[0][3], survive+jjj, newGlu)

    # print("GLUEEEEE", gluings)

    # For each edge e in tri, find one tetrahedron that will meet e after we
    # have performed the requested 2-3 move.
    edgeLocations = []
    for e in tri.edges():
        oldInd = e.index()
        # oldInd is what the edge is numbered within the triangulation
        emb = e.embedding(0)
        # take the 0th embedding, though there are 3 for every edge
        oldTet = emb.simplex()
        # oldTet is the tet given by the 0th embedding
        oldNum = emb.face()
        # oldNum is what the edge is numbered within oldTet
        try:
            i = doomedTets.index(oldTet)
        except ValueError:
            # The tetrahedron oldTet survives. Easy case
            edgeLocations.append(
                    ( oldInd, tetReIndex[ oldTet.index() ], oldNum ) )
        else:
            # The tetrahedron oldTet is doomed, but this means that e will
            # meet one of the new tetrahedra.
            # find permutation of vertices
            p = verts[i].inverse() * emb.vertices()
            # By construction, verts[i][ p[j] ] == emb.vertices()[j].
            # find apex of tet
            apex = p.inverse()[3]
            if apex in {0,1}:
                # An endpoint of edge e is incident to apex. After the 2-3 move, e will
                # be incident to the two new tetrahedra at the following indices:
                #   --> survive + ( (j+1) % 3 )
                #   --> survive + ( (j-1) % 3 )
                j = p[ 1 - apex]
                ii = (j+1)%3

            else:
                # apex in {2, 3}
                ii = p[ 5 - apex ]
            # Convert emb.vertices() into a vertex permutation that
            # describes how e will be embedded in tetrahedron survive+ii
            # after the requested 2-3 move.
            # With ii chosen as above, this is the same regardless of the
            # value of apex.
            if i == 0:
                newVertPerm = emb.vertices()

            else:
                # i == 1
                newVertPerm = ( Perm4( verts[0][3], verts[0][ii] ) *
                               triGlu.inverse() * emb.vertices() ) 

        
            edgeLocations.append( (oldInd, survive+ii, Face3_1.faceNumber(newVertPerm) ))

    # print("LOCS", edgeLocations)

    # For each face f in tri, try to see if the 0th embedding's tet survives,
    # if so, easy case where we take the reIndexed tet's face number based on
    # the embedding of face f in oldTet
    # Else, the 0th embedding's tet is doomed.
    faceLocations = []
    for f in tri.triangles():
        oldInd = f.index()
        # oldInd is what the face is numbered within the triangulation
        emb = f.embedding(0)
        oldTet = emb.simplex()
        oldNum = oldTet.index()
        # oldNum is what the face is numbered within oldTet
        if f == triangle:
            # this face is destroyed by the move and will be indexed -1
            faceLocations.append( ( oldInd, 0, -1 ) )
            continue
        try:
            i = doomedTets.index(oldTet)
        except ValueError:
            # oldTet survives
            newNum = tetReIndex[ oldNum ]
            embVert = emb.vertices()
                # verts[i] comes from the embedding of the input triangle in oldTet
                #  emb.vertices() comes from the embedding of the face f in oldTet
            faceLocations.append( (oldInd, newNum, Face3_2.faceNumber(embVert) ) )
        else:
            # # try to see if the embedding from the other side of the face is a surviving tet
            # emb2 = f.embedding(1)
            # oldTet2 = emb2.simplex()
            # oldNum2 = oldTet2.index()
            # embVert2 = emb2.vertices()
            
            # try:
            #     j = doomedTets.index(oldTet2)
            # except ValueError:
            #     # oldTet2 survives
            #     newNum2 = tetReIndex[ oldNum2 ]
            #     faceLocations.append( (oldInd, newNum2, Face3_2.faceNumber(embVert2) ) )
            # else:
            #     # this face is either a self gluing or another face besides the killed one
            #     # that is shared between the two doomed tet
            #     # If its a self gluing, then the face will be between two new tet
            #     # If not, it will become a self gluing

            #     # face verts[0][ii] of tetrahedron survive+ii will correspond to face
            #     # verts[0][ii] of doomed[0]; and
            #     # face verts[0][3] of tetrahedron survive+ii will correspond to face
            #     # verts[1][ii] of doomed[1].

            ###               doomedTet0        
            ###                _________                          
            ###              ,'\       /`.                          
            ###            ,'   \ v03 /   `.                        
            ###          ,'      \   /      `.                   
            ###         / \       \ /       / \                  
            ###        /v0j\       *       /v0l\              
            ###       /    _\..... | ...../_    \           
            ###      /_--"" /      *      \ ""--_\        
            ###      \`.v1j/      / \      \v1l,'/     
            ###       \ `./      /   \      \,' /    
            ###        \ /`.    / v0k \    ,'\ /       
            ###         \   `. /       \ ,'   /         
            ###          \    `---------'    /              
            ###           \    \       /    /            
            ###            \    \ v1k /    /            
            ###             \    \   /    /               
            ###              \    \ /    /                 
            ###               \    *    /                   
            ###   doomedTet1   \...|.../                         
            ###                 \  |  /                           
            ###                  \v13/                              
            ###                   \|/                                 
            ###                    *                           

            ###         tet survive+ii
            ###           ____ 03
            ###           |\  `.
            ###           | \    `. 
            ###           |  \      `.
            ###           |   \        `.
            ###           |    \          `.
            ###           |     \            ` . 0 (ii-1)%3
            ###           |      \          ,  / 
            ###           |       \     , '  ,'  
            ###           |        \, '     /
            ###           |     0(ii+1)%3   /
            ###           |        /     .' 
            ###           |       /     /
            ###           |      /    .' 
            ###           |     /    /
            ###           |    /   .'   
            ###           |   /   /
            ###           |  /  .' 
            ###           | /  /
            ###           |/_.'
            ###           0 ii

            if f == oldTet.face(2, (verts[i][0])):
                if i == 0:
                    # verts[0][ii] because that is always the top of tet survive+ii
                    # and i == 0 implied we were looking at an upper outer face
                    faceLocations.append( (oldInd, survive, verts[0][0]) )
                else: 
                    # verts[0][3] because that is always the top of tet survive+ii
                    # and i == 1 implied we were looking at a lower outer face
                    faceLocations.append( (oldInd, survive, verts[0][3]) )

            if f == oldTet.face(2, (verts[i][1])):
                f_1 = oldTet.face(2, (verts[i][0]))
                f_2 = oldTet.face(2, (verts[i][1]))
                if f_1 == f_2:
                    # this is a self gluing we already did
                    print('2-3 self gluing between doomed 0 and 1')
                    continue
                else:
                    if i == 0:
                        # verts[0][ii] because that is always the top of tet survive+ii
                        # and i == 0 implied we were looking at an upper outer face
                        faceLocations.append( (oldInd, survive+1, verts[0][1]) )
                    else: 
                        # verts[0][3] because that is always the top of tet survive+ii
                        # and i == 1 implied we were looking at a lower outer face
                        faceLocations.append( (oldInd, survive+1, verts[0][3]) )

            if f == oldTet.face(2, (verts[i][2])):
                f_1 = oldTet.face(2, (verts[i][0]))
                f_2 = oldTet.face(2, (verts[i][1]))
                f_3 = oldTet.face(2, (verts[i][2]))
                if f_1 == f_3:
                    # this is a self gluing we already did
                    print('2-3 self gluing between doomed 0 and 2')
                    continue
                if f_2 == f_3:
                    # this is a self gluing we already did
                    print('2-3 self gluing between doomed 1 and 2')
                    continue
                else:
                    if i == 0:
                        # verts[0][ii] because that is always the top of tet survive+ii
                        # and i == 0 implied we were looking at an upper outer face
                        faceLocations.append( (oldInd, survive+2, verts[0][2]) )
                    else: 
                        # verts[0][3] because that is always the top of tet survive+ii
                        # and i == 1 implied we were looking at a lower outer face
                        faceLocations.append( (oldInd, survive+2, verts[0][3]) )


            # for ii in range(3):
            #     if f == oldTet.face(2, (verts[i][ii])):
            #         if i == 0:
            #             # verts[0][ii] because that is always the top of tet survive+ii
            #             # and i == 0 implied we were looking at an upper outer face
            #             faceLocations.append( (oldInd, survive+ii, verts[0][ii]) )
            #         else: 
            #             # verts[0][3] because that is always the top of tet survive+ii
            #             # and i == 1 implied we were looking at a lower outer face
            #             faceLocations.append( (oldInd, survive+ii, verts[0][3]) )
                    
    print(faceLocations)

    # Remove the two doomed tetrahedra, add three new tetrahedra, and then
    # perform the gluings that we just computed.
    for d in doomedTets:
        tri.removeTetrahedron(d)

    
    tri.newTetrahedra(3)
    for me, face, you, glu in gluings:
        tri.tetrahedron(me).join( face, tri.tetrahedron(you), glu )   


    # How did edges get renumbered
    renum = {}
    for k, m, n in edgeLocations:
        renum[k] = tri.tetrahedron(m).edge(n).index()

    # How did faces get renumbered
    faceRenum = {}
    for a, b, c in faceLocations:
        if a == faceNum:
            faceRenum[a] = -1
            continue
        else:
            faceRenum[a] = tri.tetrahedron(b).triangle(c).index()

    # These are the three new faces created by the move
    # There is no significance to the ordering
    # chose face verts[0][(j-1)%3] of tet survive+j
    # though face verts[0][(j+1)%3] would also work
    faceRenum[-1] = tri.tetrahedron(survive).triangle(verts[0][2] ).index()
    faceRenum[-2] = tri.tetrahedron(survive+1).triangle(verts[0][0] ).index()
    faceRenum[-3] = tri.tetrahedron(survive+2).triangle(verts[0][1] ).index()

    # Don't forget that we created a new edge!
    renum[-1] = tri.tetrahedron(survive).edge(
            verts[0][0], verts[0][3] ).index()
    return renum, faceRenum



def threeTwoTracking( edge):
    """
    Performs a 3-2 move about the given edge, and returns a dictionary rE and rF 
    that tracks how edges and faces were relabelled as a result of this move.
    
    If the requested move is not legal, then edge.triangulation() is left
    entirely untouched, and this routine returns None.
    
    Otherwise, if the move is legal, then this routine directly modifies the
    triangulation T := edge.triangulation(). The returned dictionary rE
    is structured as follows:
    --> For each edge e with index i in T before the move, r[i] will be the 
        index of edge e in T *after* performing the move. 
    --> A 3-2 move also always destroy the edge given about which to perform
        the move. If r[i]= -1, this indicates that the edge was destroyed by 
        the move
    The returned dictionary rF is structured as follows:
    --> For each face f with index i in T before the move, r[i] will be the
        index of face f in T *after* performing the move. If r[i]= -1, this
        indicates that the face was destroyed by the move
    --> A 3-2 move also always creates one new face, and r[-1] will give the
        index of this new face.

    If edge.triangulation() is currently oriented, then this orientation will
    be preserved by the requested 3-2 move.
    """
    tri = edge.triangulation()
    
    # Is the requested 3-2 move legal?
    #
    #NOTE Triangulation3.hasPachner(e) was introduced in Regina 7.4. In older
    #       versions of Regina, equivalent functionality (checking eligibility
    #       of the move, but not performing it) was provided by
    #       Triangulation3.pachner( e, True, False ).
    if not tri.hasPachner(edge):
        return None



    # We need to work out the gluings that we need to perform before we make
    # any changes.
    doomedTets = []
    verts = []
    for emb in edge.embeddings():
        doomedTets.append( emb.simplex() )
        verts.append( emb.vertices() )
    # print("doomed", doomedTets, verts)    
    for simp in doomedTets:
        print(simp.index())
    newTetIndex = tetRenumbering(doomedTets)
    # print("NEW INDEX", newTetIndex)

 
    # doomedFaces = { doomedTets[1].face(2, verts[1][2]).index(), 
    #                doomedTets[1].face(2, verts[1][3]).index(), 
    #                doomedTets[0].face(2, verts[0][3]).index()}
    # print("FACES killed", doomedFaces)
    # print(doomedTets[1].face(2, verts[1][2]), 
    #                doomedTets[1].face(2, verts[1][3]), 
    #                doomedTets[0].face(2, verts[0][3]))
    doomedFaces = []
    for j in range(3):
        doomedFaces.append( doomedTets[j].face(2, verts[j][2]).index() )
    print("DOOOMMM FACE", doomedFaces) 
    # print(doomedTets[0].face(2, verts[0][2]), doomedTets[1].face(2, verts[1][2]), doomedTets[2].face(2, verts[2][2]))
    
    survive = tri.size() - 3
    gluings = [ ( survive, verts[1][1], survive+1,
        Perm4( verts[1][0], verts[1][1] ) ) ]
    # print("GLUE", gluings)
    # The two new tetrahedra will end up being numbered survive+j, for j in
    # {0,1}. These tetrahedra will be labelled in such a way that triangle
    # verts[1][j] of survive+j corresponds precisely to triangle verts[1][j]
    # of doomed[1], with precisely the same vertex numberings. Since this
    # doesn't tell us how doomed[1] meets the other two doomed tetrahedra,
    # we record this information now in the variable triGlu.
    #
    # With the vertices of doomed[1] labelled as in the diagram below, so that
    # the input edge is the front vertical edge, we will have the following:
    #   --> The new tetrahedron survive+0 will have triangle verts[1][0] in
    #       common with doomed[1], and will therefore appear as the lower
    #       tetrahedron in the bipyramid.
    #   --> The new tetrahedron survive+1 will have triangle verts[1][1] in
    #       common with doomed[1], and will therefore appear as the upper
    #       tetrahedron in the bipyramid.
    #
    #                            verts[1][0]
    #                                 •
    #                                /|\
    #                               / | \
    #                   verts[1][3]•--|--•verts[1][2]
    #                               \ | /
    #                                \|/
    #                                 •
    #                            verts[1][1]
    #doomedFaces.append( doomedTets[j].face(2, verts[j][2]).index() )
    ###         doomedTet[0]
    ###            ___ verts[0][0]
    ###           |\  `.
    ###           | \    `. 
    ###           |  \      `.
    ###           |   \        `.
    ###           |    \          `.
    ###           |     \            ` . verts[0][3] = verts[1][2]
    ###           |      \          ,  / 
    ###           |       \     , '  ,'  
    ###           |        \, '     /
    ###           |   verts[0][2]  /
    ###           |        /     .' 
    ###           |       /     /
    ###           |      /    .' 
    ###           |     /    /
    ###           |    /   .'   
    ###           |   /   /
    ###           |  /  .' 
    ###           | /  /
    ###           |/_.'
    ###        verts[0][1]

    ###                       doomedTet[1]
    ###                           __ verts[1][0]
    ###                        ,' |  `.
    ###                      ,'   |     `. 
    ###                    ,'     |        `.
    ###                  ,'       |           `.
    ###                ,'         |              `.
    ### verts[1][3]  ,'__________ | ________________`.  verts[1][2]
    ###              \            |                  / 
    ###               \           |                ,'  
    ###                \          |               /
    ###                 \         |              /
    ###                  \        |            .' 
    ###                   \       |           /
    ###                    \      |         .' 
    ###                     \     |        /
    ###                      \    |      .'   
    ###                       \   |     /
    ###                        \  |   .' 
    ###                         \ |  /
    ###                          \|.'
    ###                      verts[1][1]

    ###                       doomedTet[2]
    ###                           _  verts[2][0]
    ###                        ,' |\
    ###                      ,'   | \      
    ###                    ,'     |  \      
    ###                  ,'       |   \        
    ###                ,'         |    \          
    ### verts[2][2]  ,'           |     \  
    ### verts[1][3]  \ ` .        |      \            
    ###               \     `  .          \          
    ###                \          `  .     \      
    ###                 \         |     `  .\  verts[2][3]
    ###                  \        |        / 
    ###                   \       |       /
    ###                    \      |      /
    ###                     \     |     /
    ###                      \    |    /   
    ###                       \   |   /
    ###                        \  |  / 
    ###                         \ | /
    ###                          \|/
    ###                      verts[2][1]
    triGlu = [
            doomedTets[1].adjacentGluing( verts[1][3] ),  # Gluing to doomed[0]
            None,
            doomedTets[1].adjacentGluing( verts[1][2] ) ] # Gluing to doomed[2]

    print(verts)
    for j in range(2):
        # We have already glued triangle verts[1][1-j] of survive+j (to
        # triangle verts[1][j] of survive+(1-j)). We now glue the other
        # triangles of survive+j.

        # Glue triangle verts[1][j] of survive+j.
        oldAdj = doomedTets[1].adjacentSimplex( verts[1][j] )
        if oldAdj is not None:
            oldGlu = doomedTets[1].adjacentGluing( verts[1][j] )
            try:
                i = doomedTets.index(oldAdj)
            except ValueError:
                # We are gluing to a tetrahedron that survives.
                newAdj = newTetIndex[ oldAdj.index() ]
                gluings.append(
                        ( survive+j, verts[1][j], newAdj, oldGlu ) )
            else:
                # We are gluing to a doomed tetrahedron, which means that we
                # are actually supposed to glue to one of the new tetrahedra.
                jj = verts[i].inverse()[ oldGlu[ verts[1][j] ] ]
                # Do the gluing if we haven't already done it from the other
                # side.
                if jj >= j:
                    if i == 1:
                        # In this case, we know that jj == 1 and j == 0.
                        gluings.append(
                                ( survive, verts[1][0], survive+1, oldGlu ) )
                    else:
                        newGlu = ( triGlu[i].inverse() *
                                Perm4( verts[i][2+i//2], verts[i][jj] ) *
                                oldGlu )
                        gluings.append(
                                ( survive+j, verts[1][j],
                                    survive+jj, newGlu ) )

        # Glue triangle verts[1][2] of survive+j.
        oldAdj = doomedTets[2].adjacentSimplex( verts[2][j] )
        if oldAdj is not None:
            oldGlu = doomedTets[2].adjacentGluing( verts[2][j] )
            try:
                i = doomedTets.index(oldAdj)
            except ValueError:
                # We are gluing to a tetrahedron that survives.
                newAdj = newTetIndex[ oldAdj.index() ]
                newGlu = ( oldGlu *
                        Perm4( verts[2][3], verts[2][j] ) *
                        triGlu[2] )
                gluings.append(
                        ( survive+j, verts[1][2], newAdj, newGlu ) )
            else:
                # We are gluing to a doomed tetrahedron, which means that we
                # are actually supposed to glue to one of the new tetrahedra.
                jj = verts[i].inverse()[ oldGlu[ verts[2][j] ] ]
                # Do the gluing if we haven't already done it from the other
                # side.
                if jj >= j:
                    if i == 1:
                        # In this case, if jj == j then we would already have
                        # glued from the other side.
                        if jj > j:
                            # In this case, we know that jj == 1 and j == 0.
                            newGlu = ( oldGlu *
                                    Perm4( verts[2][3], verts[2][0] ) *
                                    triGlu[2] )
                            gluings.append(
                                    ( survive, verts[1][2],
                                        survive+1, newGlu ) )
                    else:
                        newGlu = ( triGlu[i].inverse() *
                                Perm4( verts[i][2+i//2], verts[i][jj] ) *
                                oldGlu *
                                Perm4( verts[2][3], verts[2][j] ) *
                                triGlu[2] )
                        gluings.append(
                                ( survive+j, verts[1][2],
                                    survive+jj, newGlu ) )

        # Glue triangle verts[1][3] of survive+j.
        oldAdj = doomedTets[0].adjacentSimplex( verts[0][j] )
        if oldAdj is not None:
            oldGlu = doomedTets[0].adjacentGluing( verts[0][j] )
            try:
                i = doomedTets.index(oldAdj)
            except ValueError:
                # We are gluing to a tetrahedron that survives.
                newAdj = newTetIndex[ oldAdj.index() ]
                newGlu = ( oldGlu *
                        Perm4( verts[0][2], verts[0][j] ) *
                        triGlu[0] )
                gluings.append(
                        ( survive+j, verts[1][3], newAdj, newGlu ) )
            else:
                # We are gluing to a doomed tetrahedron, which means that we
                # are actually supposed to glue to one of the new tetrahedra.
                jj = verts[i].inverse()[ oldGlu[ verts[0][j] ] ]

                # Do the gluing if we haven't already done it from the other
                # side.
                if jj > j:
                    # We know that jj == 1 and j == 0.
                    if i == 1:
                        newGlu = ( oldGlu *
                                Perm4( verts[0][2], verts[0][0] ) *
                                triGlu[0] )
                        gluings.append(
                                ( survive, verts[1][3], survive+1, newGlu ) )
                    else:
                        newGlu = ( triGlu[i].inverse() *
                                Perm4( verts[i][2+i//2], verts[i][1] ) *
                                oldGlu *
                                Perm4( verts[0][2], verts[0][0] ) *
                                triGlu[0] )
                        gluings.append(
                                ( survive, verts[1][3], survive+1, newGlu ) )

    # print("ALL gluings", gluings)
    # For each edge e (other than the input edge), find one tetrahedron that 
    # will meet e after we have performed the requested 3-2 move.
    edgeLocations = []
    for e in tri.edges():
        # The edge about which we perform the 3-2 move gets removed entirely.
        if e == edge:
            continue
        oldInd = e.index()
        emb = e.embedding(0)
        oldTet = emb.simplex()
        oldNum = emb.face()
        # For subsequent comments, let
        #   e := oldTet.edge( emb.edge() ).
        try:
            i = doomedTets.index(oldTet)
        except ValueError:
            # The oldTet survives.
            edgeLocations.append(
                    ( oldInd, newTetIndex[ oldTet.index() ], oldNum ) )
        else:
            # The tetrahedron oldTet is doomed, but this means that e will
            # meet one of the new tetrahedra.
            #
            # We now have two permutations of the vertices of oldTet:
            #   --> verts[i], which comes from the embedding of the input edge
            #       in oldTet
            #   --> emb.vertices(), which comes from the embedding of the edge
            #       e in oldTet
            p = verts[i].inverse() * emb.vertices()
            # By construction, verts[i][ p[j] ] == emb.vertices()[j].

            # Find suitable ii such that e will be incident to tetrahedron
            # survive+ii after performing the requested 3-2 move. This will
            # depend on whether e has one of its endpoints at an apex of the
            # bipyramid.
            top = p.inverse()[0]
            bot = p.inverse()[1]
            # Note that at most one of top or bot is in {0,1} (otherwise we
            # would have e == edge).
            if top in {0,1}:
                # The edge e is incident to the apex at vertex 0 of the input
                # edge.
                ii = 1
            elif bot in {0,1}:
                # The edge e is incident to the apex at vertex 1 of the input
                # edge.
                ii = 0
            else:
                # The edge e runs along the "equator" of the bipyramid, so
                # either choice of ii in {0,1} would work.
                ii = 0

            # Convert emb.vertices() into a vertex permutation that
            # describes how e will be embedded in tetrahedron survive+ii
            # after the requested 2-3 move.
            #
            # With ii chosen as above, this is the same regardless of the
            # values of top and bot.
            #
            # Recall that triangle verts[1][ii] of tetrahedron survive+ii
            # corresponds precisely to triangle verts[1][ii] of doomed[1],
            # with precisely the same vertex numberings.
            if i == 1:
                newVertPerm = emb.vertices()
            elif i == 0:
                #
                #     Tetrahedron doomed[1]          Tetrahedron doomed[0]
                #
                #          verts[1][ii]                   verts[0][ii]
                #               •                              •
                #              /|\                            /|\
                #             / | \                          / | \
                # verts[1][3]•--|--•verts[1][2]  verts[0][3]•--|--•verts[0][2]
                #             \ | /                          \ | /
                #              \|/                            \|/
                #               •                              •
                #          verts[1][1-ii]                 verts[0][1-ii]
                #
                newVertPerm = ( Perm4( verts[1][ii], verts[1][3] ) *
                               triGlu[0].inverse() * emb.vertices() )
            else:   # i == 2
                #
                #     Tetrahedron doomed[2]          Tetrahedron doomed[1]
                #
                #          verts[2][ii]                   verts[1][ii]
                #               •                              •
                #              /|\                            /|\
                #             / | \                          / | \
                # verts[2][3]•--|--•verts[2][2]  verts[1][3]•--|--•verts[1][2]
                #             \ | /                          \ | /
                #              \|/                            \|/
                #               •                              •
                #          verts[2][1-ii]                 verts[1][1-ii]
                #
                newVertPerm = ( Perm4( verts[1][ii], verts[1][2] ) *
                               triGlu[2].inverse() * emb.vertices() )

            edgeLocations.append(
                    ( oldInd, survive+ii, Face3_1.faceNumber(newVertPerm) ) )
    # print("EDGEs", edgeLocations)

    faceLocations = []
    for f in tri.triangles():
        oldInd = f.index()
        # oldInd is what the face is numbered within the triangulation
        emb = f.embedding(0)
        oldTet = emb.simplex()
        oldNum = oldTet.index()
        print(f, oldNum)
        # oldNum is what the face is numbered within oldTet
        if oldInd in doomedFaces:
            # this face is destroyed by the move and will be indexed -1
            faceLocations.append( ( oldInd, 0, -1 ) )
            print('killed')
            continue
        try:
            i = doomedTets.index(oldTet)
        except ValueError:
            # oldTet survives
            newNum = newTetIndex[ oldNum ]
            embVert = emb.vertices()
                # verts[i] comes from the embedding of the input triangle in oldTet
                #  emb.vertices() comes from the embedding of the face f in oldTet
            faceLocations.append( (oldInd, newNum, Face3_2.faceNumber(embVert) ) )
            print(oldInd, newNum, Face3_2.faceNumber(embVert))
        else:
            print(i)
            # # try to see if the embedding from the other side of the face is a surviving tet
            # emb2 = f.embedding(1)
            # oldTet2 = emb2.simplex()
            # oldNum2 = oldTet2.index()
            # embVert2 = emb2.vertices()
            # print("FACE LOCS CHECK 2", f, "index=", oldInd, "emb2=", emb2, "Tet=", oldTet2, "oldNum2=", oldNum2)
            # try:
            #     j = doomedTets.index(oldTet2)
            # except ValueError:
            #     # oldTet2 survives
            #     newNum2 = newTetIndex[ oldNum2 ]
            #     faceLocations.append( (oldInd, newNum2, Face3_2.faceNumber(embVert2) ) )
            # else:
                # this face is either a self gluing or another face besides the killed one
                # that is shared between the two doomed tet
                # If its a self gluing, then the face will be between two new tet
                # If not, it will become a self gluing

                # face verts[0][ii] of tetrahedron survive+ii will correspond to face
                # verts[0][ii] of doomed[0]; and
                # face verts[0][3] of tetrahedron survive+ii will correspond to face
                # verts[1][ii] of doomed[1].
            # for ii in range(2):
            #     if f == oldTet.face(2, (verts[i][ii])):
            #         # if j == 1:
            #         #     faceLocations.append( (oldInd, survive+ii, verts[1][ii]) )
            #         # else:
            #         faceLocations.append( (oldInd, survive+ii, verts[i][ii]) )



            # for ii in range(2):
            #     if f == oldTet.face(2, (verts[i][ii])):
            #         print('vert check', verts[i][ii])
            #         if i == 0:
            #             faceLocations.append( (oldInd, survive+ii, verts[1][3]) )
            #         if i == 1:
            #             faceLocations.append( (oldInd, survive+ii, verts[1][ii]) )
            #         if i ==2:
            #             faceLocations.append( (oldInd, survive+ii, verts[1][2]) )
            
            if f == oldTet.face(2, (verts[i][0])):
                if i == 0:
                    faceLocations.append( (oldInd, survive, verts[1][3]) )
                if i == 1:
                    faceLocations.append( (oldInd, survive, verts[1][0]) )
                if i ==2:
                    faceLocations.append( (oldInd, survive, verts[1][2]) )

            if f == oldTet.face(2, (verts[i][1])):
                f_1 = oldTet.face(2, (verts[i][0]))
                f_2 = oldTet.face(2, (verts[i][1]))
                if f_1 == f_2:
                    # this is a self gluing which we have already done
                    print('3-2 self gluing between doomed 0 and 1')
                    continue
                else:
                    # not a self gluing
                    if i == 0:
                        faceLocations.append( (oldInd, survive+1, verts[1][3]) )
                    if i == 1:
                        faceLocations.append( (oldInd, survive+1, verts[1][1]) )
                    if i ==2:
                        faceLocations.append( (oldInd, survive+1, verts[1][2]) )
            

    print(faceLocations)
                      
    removeIndex = edge.index() # Need to remember this for later.

    # Remove the three doomed tetrahedra, add two new tetrahedra, and then
    # perform the gluings that we just computed.
    removeIndex = edge.index() # Need to remember this for later.
    for d in doomedTets:
        tri.removeTetrahedron(d)
    tri.newTetrahedra(2)
    for me, face, you, glu in gluings:
        tri.tetrahedron(me).join( face, tri.tetrahedron(you), glu )

    # How did the edges get renumbered?
    edgeRenum = {}
    for k, m, n in edgeLocations:
        edgeRenum[k] = tri.tetrahedron(m).edge(n).index()

    # Don't forget that we removed the given edge!
    edgeRenum[ removeIndex ] = -1

   # How did faces get renumbered
    faceRenum = {}
    for a, b, c in faceLocations:
        if c == -1:
            faceRenum[a] = -1
            continue
        else:
            faceRenum[a] = tri.tetrahedron(b).triangle(c).index()

    # There is one new face created by the move
    faceRenum[-1] = tri.tetrahedron(survive).triangle(verts[1][1] ).index()

    return edgeRenum, faceRenum

